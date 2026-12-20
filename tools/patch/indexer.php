<?php
/**
 * Keeps the search index up to date.
 * - Extracted data lives in post meta "_qsss" (auto) and "_qsss_override" (your corrections).
 * - The browser downloads one compact JSON file: /wp-content/uploads/qs-smart-search/index.json
 * Nothing here edits post content or the post's modified date.
 */
if ( ! defined( 'ABSPATH' ) ) { exit; }

class QSSS_Indexer {

	const META     = '_qsss';
	const OVERRIDE = '_qsss_override';
	const OPT      = 'qsss_settings';
	const CRON     = 'qsss_hourly_rebuild';

	private static $rebuild_queued = false;
	private static $purge_queued   = false;
	private static $changed        = array(); // post IDs changed in this request (20 Dec 2026: per-post update)

	public static function init() {
		add_action( 'save_post_post', array( __CLASS__, 'on_save' ), 50, 2 );
		add_action( 'transition_post_status', array( __CLASS__, 'on_transition' ), 50, 3 );
		add_action( 'trashed_post', array( __CLASS__, 'queue_purge' ), 10, 1 );
		add_action( 'deleted_post', array( __CLASS__, 'queue_purge' ), 10, 1 );
		add_action( 'set_object_terms', array( __CLASS__, 'on_terms' ), 50, 4 );
		add_action( 'updated_post_meta', array( __CLASS__, 'on_meta' ), 50, 3 );
		add_action( 'added_post_meta', array( __CLASS__, 'on_meta' ), 50, 3 );
		add_action( 'deleted_post_meta', array( __CLASS__, 'on_meta' ), 50, 3 );
		add_action( 'shutdown', array( __CLASS__, 'maybe_build_on_shutdown' ) );
		add_action( self::CRON, array( __CLASS__, 'cron_build' ) );
		add_action( 'qsss_after_build', array( __CLASS__, 'after_build' ) );
		add_action( 'init', array( __CLASS__, 'daily_schedule' ) );
		add_action( 'rest_api_init', array( __CLASS__, 'rest' ) );
	}

	/* ---------------------------------------------------------------- settings */

	public static function defaults() {
		$exclude = array();
		foreach ( array( 'mock-test', 'exam-quiz', 'uncategorized' ) as $slug ) {
			$t = get_category_by_slug( $slug );
			if ( $t ) { $exclude[] = (int) $t->term_id; }
		}
		return array(
			'exclude_cats' => $exclude,
			'hide_meta'    => self::guess_hide_meta(),
			'max_age_days' => 0, // 0 = keep all posts in the index
		);
	}

	public static function settings() {
		$s = get_option( self::OPT );
		if ( ! is_array( $s ) ) {
			$s = self::defaults();
			update_option( self::OPT, $s, false );
		}
		$s = wp_parse_args( $s, array( 'exclude_cats' => array(), 'hide_meta' => '', 'max_age_days' => 0 ) );
		// 1.0.0 could pick another plugin's key (e.g. Complianz cookie banner); fix it once.
		if ( empty( $s['hide_fixed'] ) ) {
			if ( '' === $s['hide_meta'] || preg_match( '/^(cmplz|_ez-toc|_yoast|rank_math|_elementor)/', $s['hide_meta'] ) ) {
				$s['hide_meta'] = self::guess_hide_meta();
			}
			$s['hide_fixed'] = 1;
			update_option( self::OPT, $s, false );
		}
		return $s;
	}

	/** Finds the meta key used by the "soft launch" snippet (posts hidden from listings). */
	public static function guess_hide_meta() {
		$keys = self::hide_meta_candidates();
		return $keys ? $keys[0] : '';
	}

	public static function hide_meta_candidates() {
		global $wpdb;
		$rows = $wpdb->get_col( "SELECT DISTINCT meta_key FROM {$wpdb->postmeta} WHERE (meta_key LIKE '%soft%' OR meta_key LIKE '%launch%' OR meta_key LIKE '%hide%' OR meta_key LIKE '%hidden%') AND meta_key NOT LIKE '\\_qsss%' AND meta_key NOT LIKE '\\_oembed%' LIMIT 20" );
		$pref = array();
		foreach ( (array) $rows as $k ) {
			if ( preg_match( '/^(cmplz|_ez-toc|_yoast|rank_math|_elementor|_wp_|_oembed)/', $k ) ) { continue; }
			$score = ( false !== stripos( $k, 'soft' ) ? 3 : 0 ) + ( false !== stripos( $k, 'launch' ) ? 3 : 0 ) + ( false !== stripos( $k, 'publish' ) ? 2 : 0 ) + ( 0 === stripos( $k, '_qs' ) || 0 === stripos( $k, 'qs_' ) ? 2 : 0 ) + ( false !== stripos( $k, 'hid' ) ? 1 : 0 );
			$pref[ $k ] = $score;
		}
		arsort( $pref );
		return array_keys( $pref );
	}

	public static function activate() {
		self::settings();
		if ( ! wp_next_scheduled( self::CRON ) ) {
			wp_schedule_event( time() + 300, 'hourly', self::CRON );
		}
		update_option( 'qsss_needs_rebuild', 1, false );
	}

	public static function deactivate() {
		wp_clear_scheduled_hook( self::CRON );
		wp_clear_scheduled_hook( 'qsss_daily_refresh' );
	}

	/* ---------------------------------------------------------------- hooks */

	public static function on_save( $post_id, $post ) {
		if ( wp_is_post_revision( $post_id ) || wp_is_post_autosave( $post_id ) ) { return; }
		self::$changed[ (int) $post_id ] = 1;
		if ( 'publish' === $post->post_status ) {
			self::extract_and_store( $post );
			self::$purge_queued = true; // published / updated post: refresh the list pages too
		}
		self::queue_build();
	}

	public static function on_transition( $new, $old, $post ) {
		if ( 'post' !== $post->post_type || $new === $old ) { return; }
		if ( 'publish' === $new || 'publish' === $old ) {
			self::$changed[ (int) $post->ID ] = 1;
			if ( 'publish' === $new ) { self::extract_and_store( $post ); }
			self::$purge_queued = true;
			self::queue_build();
		}
	}

	public static function on_terms( $object_id, $terms, $tt_ids, $taxonomy ) {
		if ( 'category' === $taxonomy && 'post' === get_post_type( $object_id ) ) { self::$changed[ (int) $object_id ] = 1; self::queue_build(); }
	}

	public static function on_meta( $meta_ids, $object_id, $meta_key ) {
		$s = self::settings();
		if ( $s['hide_meta'] && $meta_key === $s['hide_meta'] ) { self::$changed[ (int) $object_id ] = 1; self::queue_build(); }
	}

	public static function queue_build() { self::$rebuild_queued = true; }

	public static function queue_purge( $post_id = 0 ) { if ( $post_id ) { self::$changed[ (int) $post_id ] = 1; } self::$purge_queued = true; self::$rebuild_queued = true; }

	public static function maybe_build_on_shutdown() {
		if ( ! self::$rebuild_queued ) { return; }
		self::$rebuild_queued = false;
		// Send the response to the editor first, then update in the background of this request.
		if ( function_exists( 'litespeed_finish_request' ) ) { litespeed_finish_request(); }
		elseif ( function_exists( 'fastcgi_finish_request' ) ) { fastcgi_finish_request(); }
		// 20 Dec 2026: replace only the changed posts' rows in index.json (1-2 small reads),
		// instead of rebuilding all posts. Full rebuild runs once a night (daily_schedule).
		$ok = self::$changed ? self::update_rows( array_keys( self::$changed ) ) : false;
		if ( ! $ok ) { self::build_file(); }
		self::$changed = array();
		// Clear cached copies of Upcoming Events / Active Jobs / Exam Calendar (purge only, no re-save).
		if ( self::$purge_queued && class_exists( 'QSSS_Events' ) ) {
			self::$purge_queued = false;
			QSSS_Events::daily_refresh();
			update_option( 'qsss_events_refreshed', time(), false );
		}
		// Exam calendar auto-add reads many posts: run it once, 5 minutes after the last change.
		if ( ! wp_next_scheduled( 'qsss_after_build' ) ) {
			wp_schedule_single_event( time() + 300, 'qsss_after_build' );
		}
	}

	public static function after_build() { do_action( 'qsss_index_built' ); }

	/** Full rebuild once a day at 03:30 (site time) instead of every hour. */
	public static function daily_schedule() {
		if ( 'daily' === wp_get_schedule( self::CRON ) ) { return; }
		wp_clear_scheduled_hook( self::CRON );
		$t = new DateTime( 'tomorrow 03:30', wp_timezone() );
		wp_schedule_event( $t->getTimestamp(), 'daily', self::CRON );
	}

	/** Index row for one post, or null when the post should not be in the index. */
	public static function make_row( $id, $s, $home ) {
		$p = get_post( $id );
		if ( ! $p || 'post' !== $p->post_type || 'publish' !== $p->post_status || '' !== $p->post_password ) { return null; }
		$cats = array_map( 'intval', wp_get_post_categories( $id ) );
		if ( $s['exclude_cats'] && array_intersect( $cats, array_map( 'intval', $s['exclude_cats'] ) ) ) { return null; }
		if ( ! empty( $s['max_age_days'] ) && strtotime( $p->post_date_gmt . ' UTC' ) < time() - (int) $s['max_age_days'] * DAY_IN_SECONDS ) { return null; }
		if ( $s['hide_meta'] ) {
			$hv = get_post_meta( $id, $s['hide_meta'], true );
			if ( $hv && ! in_array( strtolower( (string) $hv ), array( '0', 'no', 'off', 'false', 'released' ), true ) ) { return null; }
		}
		$auto = self::get_data( $id, true );
		$d    = self::merged( $id, $auto );
		if ( ! empty( $d['exclude'] ) ) { return null; }
		$ov   = get_post_meta( $id, self::OVERRIDE, true );
		$o_ld = is_array( $ov ) && ! empty( $ov['ld'] );
		$url  = get_permalink( $p );
		if ( 0 === strpos( $url, $home ) ) { $url = substr( $url, strlen( $home ) ); }
		$title = html_entity_decode( get_the_title( $p ), ENT_QUOTES | ENT_HTML5, 'UTF-8' );
		return array(
			$id, $title, $url, substr( $p->post_date, 0, 10 ), $cats,
			isset( $d['org'] ) ? (string) $d['org'] : '',
			isset( $d['posts'] ) ? (string) $d['posts'] : '',
			isset( $d['q'] ) ? array_values( (array) $d['q'] ) : array(),
			isset( $d['s'] ) ? array_values( (array) $d['s'] ) : array(),
			isset( $d['b'] ) ? array_values( (array) $d['b'] ) : array(),
			isset( $d['amin'] ) ? $d['amin'] : null,
			isset( $d['amax'] ) ? $d['amax'] : null,
			isset( $d['acut'] ) ? (string) $d['acut'] : '',
			isset( $d['vac'] ) ? $d['vac'] : null,
			isset( $d['sd'] ) ? (string) $d['sd'] : '',
			isset( $d['ld'] ) ? (string) $d['ld'] : '',
			isset( $d['kw'] ) ? (string) $d['kw'] : '',
			substr( $p->post_modified, 0, 10 ),
			isset( $d['ldl'] ) ? (string) $d['ldl'] : '',
			! empty( $d['ongoing'] ) ? 1 : 0,
			! empty( $d['sn'] ) ? (string) $d['sn'] : self::short_name( $title ),
			( ! empty( $d['lds'] ) && empty( $o_ld ) ) ? $d['lds'] : array(),
		);
	}

	/** Replace the rows of the given posts in index.json. False = file missing/unreadable (caller rebuilds). */
	public static function update_rows( $ids ) {
		$u    = self::upload_dir();
		$file = $u['dir'] . '/index.json';
		if ( ! file_exists( $file ) ) { return false; }
		$fh = @fopen( $u['dir'] . '/index.lock', 'c' );
		if ( $fh ) { @flock( $fh, LOCK_EX ); }
		$data = json_decode( (string) @file_get_contents( $file ), true );
		if ( ! is_array( $data ) || ! isset( $data['p'] ) || ! is_array( $data['p'] ) ) {
			if ( $fh ) { flock( $fh, LOCK_UN ); fclose( $fh ); }
			return false;
		}
		$s    = self::settings();
		$home = untrailingslashit( home_url() );
		$ids  = array_map( 'intval', $ids );
		$rows = array();
		foreach ( $data['p'] as $r ) { if ( ! in_array( (int) $r[0], $ids, true ) ) { $rows[] = $r; } }
		foreach ( $ids as $id ) {
			$row = self::make_row( $id, $s, $home );
			if ( $row ) { $rows[] = $row; }
		}
		// newest first, same order as the full build
		usort( $rows, function ( $a, $b ) { return strcmp( $b[3], $a[3] ) ?: ( (int) $b[0] - (int) $a[0] ); } );
		$data['p']   = $rows;
		$data['gen'] = current_time( 'mysql' );
		$json = wp_json_encode( $data );
		$ok   = $json && false !== @file_put_contents( $file . '.tmp', $json ) && @rename( $file . '.tmp', $file );
		if ( $fh ) { flock( $fh, LOCK_UN ); fclose( $fh ); }
		return (bool) $ok;
	}

	public static function cron_build() { self::build_file(); }

	/** Categories shown on the automatic Active Govt Jobs page. */
	public static function active_cat_ids() {
		$s = self::settings();
		if ( isset( $s['active_cats'] ) && is_array( $s['active_cats'] ) ) { return array_map( 'intval', $s['active_cats'] ); }
		$ids = array();
		foreach ( array( 'latest-jobs', 'admission', 'govt-scheme' ) as $slug ) {
			$t = get_category_by_slug( $slug );
			if ( $t ) { $ids[] = (int) $t->term_id; }
		}
		return $ids;
	}

	/** "UPPSC PCS J Recruitment 2026 Notification OUT For ...; Apply Online" -> "UPPSC PCS J Recruitment 2026". */
	public static function short_name( $title ) {
		$t = trim( preg_replace( '/\s+/u', ' ', $title ) );
		$cut = preg_split( '/\s*(?::|;|\s[-–—]\s|\s\[|\bNotification\b|\bNotice\b|\bApply\b|\bOnline Form\b|\bOffline Form\b|\bOUT\b|\bOut\b|\bReleased\b|\bLast Date\b|\bfor \d)/u', $t, 2 );
		$s = trim( $cut[0], " ,.-–" );
		if ( function_exists( 'mb_strlen' ) ? mb_strlen( $s ) < 12 : strlen( $s ) < 12 ) { $s = $t; }
		if ( function_exists( 'mb_strlen' ) && mb_strlen( $s ) > 110 ) { $s = rtrim( mb_substr( $s, 0, 108 ) ) . '…'; }
		return $s;
	}

	/* ---------------------------------------------------------------- extraction */

	public static function extract_and_store( $post ) {
		$post = get_post( $post );
		if ( ! $post ) { return array(); }
		$data          = QSSS_Extractor::extract( $post->post_title, $post->post_content );
		$data['mod']   = $post->post_modified_gmt;
		// update_post_meta does not touch post_modified, so post order / "updated" dates stay as they are.
		update_post_meta( $post->ID, self::META, $data );
		return $data;
	}

	public static function get_data( $post_id, $allow_extract = true ) {
		$d = get_post_meta( $post_id, self::META, true );
		if ( ( ! is_array( $d ) || empty( $d['ver'] ) || (int) $d['ver'] < QSSS_Extractor::VERSION ) && $allow_extract ) {
			$d = self::extract_and_store( $post_id );
		}
		return is_array( $d ) ? $d : array();
	}

	/** Auto data with your corrections applied. */
	public static function merged( $post_id, $auto = null ) {
		$d = null === $auto ? self::get_data( $post_id ) : $auto;
		if ( ! is_array( $d ) ) { $d = array(); }
		$o = get_post_meta( $post_id, self::OVERRIDE, true );
		if ( is_array( $o ) ) {
			foreach ( array( 'org', 'posts', 'acut', 'sd', 'ld', 'ldl', 'sn' ) as $k ) {
				if ( isset( $o[ $k ] ) && '' !== $o[ $k ] ) { $d[ $k ] = $o[ $k ]; }
			}
			foreach ( array( 'amin', 'amax', 'vac' ) as $k ) {
				if ( isset( $o[ $k ] ) && '' !== $o[ $k ] ) { $d[ $k ] = 'none' === $o[ $k ] ? null : (int) $o[ $k ]; }
			}
			foreach ( array( 'q', 's', 'b' ) as $k ) {
				if ( ! empty( $o[ $k . '_on' ] ) ) { $d[ $k ] = isset( $o[ $k ] ) ? array_values( (array) $o[ $k ] ) : array(); }
			}
			if ( ! empty( $o['exclude'] ) ) { $d['exclude'] = 1; }
			if ( ! empty( $o['ongoing'] ) ) { $d['ongoing'] = 1; }
		}
		return $d;
	}

	/* ---------------------------------------------------------------- queries */

	/** IDs of published posts that belong in the index. */
	public static function post_ids( $limit = -1, $offset = 0 ) {
		$s    = self::settings();
		$args = array(
			'post_type'              => 'post',
			'post_status'            => 'publish',
			'fields'                 => 'ids',
			'posts_per_page'         => $limit,
			'offset'                 => $offset,
			'orderby'                => 'date',
			'order'                  => 'DESC',
			'has_password'           => false,
			'no_found_rows'          => true,
			'suppress_filters'       => true,
			'ignore_sticky_posts'    => true,
			'update_post_meta_cache' => false,
			'update_post_term_cache' => false,
		);
		if ( $s['exclude_cats'] ) { $args['category__not_in'] = array_map( 'intval', $s['exclude_cats'] ); }
		if ( ! empty( $s['max_age_days'] ) ) { $args['date_query'] = array( array( 'after' => (int) $s['max_age_days'] . ' days ago' ) ); }
		$q = new WP_Query( $args );
		return array_map( 'intval', $q->posts );
	}

	public static function count_posts() {
		return count( self::post_ids() );
	}

	/* ---------------------------------------------------------------- file */

	public static function upload_dir() {
		$u = wp_upload_dir( null, false );
		return array(
			'dir' => trailingslashit( $u['basedir'] ) . 'qs-smart-search',
			'url' => trailingslashit( $u['baseurl'] ) . 'qs-smart-search',
		);
	}

	public static function index_url() {
		$u = self::upload_dir();
		return set_url_scheme( $u['url'] . '/index.json' );
	}

	/**
	 * Builds the JSON file the browser searches. Fast: reads stored meta only;
	 * posts not yet extracted are extracted here (up to $extract_cap per run).
	 */
	public static function build_file( $extract_cap = 200 ) {
		@set_time_limit( 120 );
		$s       = self::settings();
		$ids     = self::post_ids();
		$rows    = array();
		$pending = 0;
		$stats   = array( 'total' => 0, 'jobs' => 0, 'age' => 0, 'qual' => 0, 'state' => 0, 'ld' => 0, 'vac' => 0 );
		$jobcat  = get_category_by_slug( 'latest-jobs' );
		$jobcat  = $jobcat ? (int) $jobcat->term_id : 0;
		$home    = untrailingslashit( home_url() );

		global $wpdb;
		foreach ( array_chunk( $ids, 300 ) as $chunk ) {
			// Light rows only (no post_content) to keep memory and time low.
			$in    = implode( ',', array_map( 'intval', $chunk ) );
			$light = array();
			foreach ( (array) $wpdb->get_results( "SELECT ID, post_author, post_title, post_name, post_date, post_date_gmt, post_modified, post_modified_gmt, post_type, post_status, post_parent, '' AS post_content, '' AS post_password FROM {$wpdb->posts} WHERE ID IN ($in)" ) as $r ) {
				$light[ (int) $r->ID ] = new WP_Post( $r );
			}
			update_meta_cache( 'post', $chunk );
			update_object_term_cache( $chunk, 'post' );
			foreach ( $chunk as $id ) {
				$p = isset( $light[ $id ] ) ? $light[ $id ] : null;
				if ( ! $p ) { continue; }
				if ( $s['hide_meta'] ) {
					$hv = get_post_meta( $id, $s['hide_meta'], true );
					if ( $hv && ! in_array( strtolower( (string) $hv ), array( '0', 'no', 'off', 'false', 'released' ), true ) ) { continue; }
				}
				$auto = get_post_meta( $id, self::META, true );
				if ( ! is_array( $auto ) || empty( $auto['ver'] ) || (int) $auto['ver'] < QSSS_Extractor::VERSION ) {
					if ( $extract_cap > 0 ) {
						$auto = self::extract_and_store( $id );
						$extract_cap--;
					} else {
						// not re-read yet: keep the older data rather than showing the post empty
						$auto = is_array( $auto ) ? $auto : array();
						$pending++;
					}
				}
				$d = self::merged( $id, $auto );
				$ov   = get_post_meta( $id, self::OVERRIDE, true );
				$o_ld = is_array( $ov ) && ! empty( $ov['ld'] );
				if ( ! empty( $d['exclude'] ) ) { continue; }
				$cats = wp_get_post_categories( $id );
				$url  = get_permalink( $p );
				if ( 0 === strpos( $url, $home ) ) { $url = substr( $url, strlen( $home ) ); }
				$title = html_entity_decode( get_the_title( $p ), ENT_QUOTES | ENT_HTML5, 'UTF-8' );
				$rows[] = array(
					$id,
					$title,
					$url,
					substr( $p->post_date, 0, 10 ),
					array_map( 'intval', $cats ),
					isset( $d['org'] ) ? (string) $d['org'] : '',
					isset( $d['posts'] ) ? (string) $d['posts'] : '',
					isset( $d['q'] ) ? array_values( (array) $d['q'] ) : array(),
					isset( $d['s'] ) ? array_values( (array) $d['s'] ) : array(),
					isset( $d['b'] ) ? array_values( (array) $d['b'] ) : array(),
					isset( $d['amin'] ) ? $d['amin'] : null,
					isset( $d['amax'] ) ? $d['amax'] : null,
					isset( $d['acut'] ) ? (string) $d['acut'] : '',
					isset( $d['vac'] ) ? $d['vac'] : null,
					isset( $d['sd'] ) ? (string) $d['sd'] : '',
					isset( $d['ld'] ) ? (string) $d['ld'] : '',
					isset( $d['kw'] ) ? (string) $d['kw'] : '',
					substr( $p->post_modified, 0, 10 ),
					isset( $d['ldl'] ) ? (string) $d['ldl'] : '',
					! empty( $d['ongoing'] ) ? 1 : 0,
					! empty( $d['sn'] ) ? (string) $d['sn'] : self::short_name( $title ),
					( ! empty( $d['lds'] ) && empty( $o_ld ) ) ? $d['lds'] : array(),
				);
				$stats['total']++;
				if ( $jobcat && in_array( $jobcat, $cats, true ) ) {
					$stats['jobs']++;
					if ( isset( $d['amax'] ) || isset( $d['amin'] ) ) { $stats['age']++; }
					if ( ! empty( $d['q'] ) ) { $stats['qual']++; }
					if ( ! empty( $d['s'] ) ) { $stats['state']++; }
					if ( ! empty( $d['ld'] ) ) { $stats['ld']++; }
					if ( ! empty( $d['vac'] ) ) { $stats['vac']++; }
				}
			}
			wp_cache_delete_multiple( $chunk, 'post_meta' );
		}

		$cats = array();
		foreach ( get_categories( array( 'hide_empty' => true ) ) as $c ) {
			if ( in_array( (int) $c->term_id, array_map( 'intval', $s['exclude_cats'] ), true ) ) { continue; }
			$cats[] = array( (int) $c->term_id, html_entity_decode( $c->name, ENT_QUOTES, 'UTF-8' ), $c->slug );
		}
		$Q = array();
		foreach ( qsss_qualifications() as $k => $v ) { $Q[] = array( $k, $v[0], $v[1], $v[2] ); }
		$S = array();
		foreach ( qsss_states() as $k => $v ) { $S[] = array( $k, $v[0], $v[1] ); }
		$B = array();
		foreach ( qsss_sectors() as $k => $v ) { $B[] = array( $k, $v[0], $v[1] ); }

		$payload = array(
			'v'    => 1,
			'gen'  => current_time( 'mysql' ),
			'home' => $home,
			'job'  => $jobcat,
			'act'  => self::active_cat_ids(),
			'cats' => $cats,
			'Q'    => $Q,
			'S'    => $S,
			'B'    => $B,
			'syn'  => qsss_synonyms(),
			'p'    => $rows,
		);
		// Default flags escape unicode to \uXXXX, so the file stays plain ASCII.
		$json = wp_json_encode( $payload );
		if ( ! $json ) { return false; }

		$u = self::upload_dir();
		if ( ! wp_mkdir_p( $u['dir'] ) ) { return false; }
		$ht = $u['dir'] . '/.htaccess';
		if ( ! file_exists( $ht ) ) {
			@file_put_contents( $ht, "<IfModule mod_headers.c>\n<FilesMatch \"\\.json$\">\nHeader set Cache-Control \"public, max-age=300\"\nHeader set X-Robots-Tag \"noindex\"\n</FilesMatch>\n</IfModule>\n<IfModule mod_deflate.c>\nAddOutputFilterByType DEFLATE application/json\n</IfModule>\n" );
		}
		@file_put_contents( $u['dir'] . '/index.html', '' );
		$tmp = $u['dir'] . '/index.json.tmp';
		$ok  = false !== @file_put_contents( $tmp, $json );
		if ( $ok ) { $ok = @rename( $tmp, $u['dir'] . '/index.json' ); }
		update_option( 'qsss_index_meta', array(
			'time'    => time(),
			'bytes'   => strlen( $json ),
			'stats'   => $stats,
			'pending' => $pending,
			'file_ok' => (bool) $ok,
		), false );
		if ( ! $ok ) { set_transient( 'qsss_json_fallback', $json, DAY_IN_SECONDS ); }
		else { delete_transient( 'qsss_json_fallback' ); }
		if ( 0 === $pending ) {
			delete_option( 'qsss_needs_rebuild' );
			do_action( 'qsss_index_built' ); // e.g. add new exam dates to the calendar
		}
		return $ok;
	}

	/* ---------------------------------------------------------------- REST fallback */

	public static function rest() {
		register_rest_route( 'qsss/v1', '/index', array(
			'methods'             => 'GET',
			'permission_callback' => '__return_true',
			'callback'            => array( __CLASS__, 'rest_index' ),
		) );
	}

	public static function rest_index() {
		$u    = self::upload_dir();
		$file = $u['dir'] . '/index.json';
		$json = file_exists( $file ) ? file_get_contents( $file ) : get_transient( 'qsss_json_fallback' );
		if ( ! $json ) {
			self::build_file();
			$json = file_exists( $file ) ? file_get_contents( $file ) : get_transient( 'qsss_json_fallback' );
		}
		header( 'Content-Type: application/json; charset=utf-8' );
		header( 'Cache-Control: public, max-age=300' );
		echo $json; // phpcs:ignore
		exit;
	}
}
