<?php
/**
 * Dashboard → Upcoming Events: everything happening in the next days (apply start, last date,
 * late-fee last date, exams, admit cards, answer keys, corrections, results, interviews),
 * built from your posts and the Exam Calendar. Recomputed automatically each new day.
 */
if ( ! defined( 'ABSPATH' ) ) { exit; }

class QSSS_Events {

	const DAYS = 10;

	public static $types = array(
		'last'       => array( 'Last date', '#c62828', '#fde8e7' ),
		'late'       => array( 'Last date (late fee)', '#b3261e', '#fff0ee' ),
		'start'      => array( 'Apply starts', '#17703a', '#e5f6ea' ),
		'exam'       => array( 'Exam', '#1652b5', '#e7f0ff' ),
		'admit'      => array( 'Admit card / city slip', '#6a2fb5', '#f2eaff' ),
		'key'        => array( 'Answer key / objection', '#0b6d6d', '#e3f6f6' ),
		'correction' => array( 'Correction window', '#8a5a00', '#fff4d6' ),
		'result'     => array( 'Result / merit', '#17703a', '#e5f6ea' ),
		'interview'  => array( 'Interview / DV / physical', '#455468', '#eef1f5' ),
		'notice'     => array( 'Notification / notice', '#455468', '#eef1f5' ),
		'other'      => array( 'Other', '#455468', '#eef1f5' ),
	);

	public static function init() {
		add_action( 'wp_dashboard_setup', array( __CLASS__, 'widget' ) );
		add_action( 'admin_menu', array( __CLASS__, 'menu' ) );
		add_shortcode( 'qs_upcoming_events', array( __CLASS__, 'shortcode' ) );
		add_action( 'wp_enqueue_scripts', array( __CLASS__, 'assets' ), 8 );
		add_action( 'qsss_daily_refresh', array( __CLASS__, 'daily_refresh' ) );
		add_action( 'admin_post_qsss_events_refresh', array( __CLASS__, 'handle_refresh' ) );
		add_action( 'admin_bar_menu', array( __CLASS__, 'admin_bar' ), 90 );
		add_action( 'admin_notices', array( __CLASS__, 'refreshed_notice' ) );
		if ( ! wp_next_scheduled( 'qsss_daily_refresh' ) ) {
			$t = new DateTime( 'tomorrow 00:05', wp_timezone() );
			wp_schedule_event( $t->getTimestamp(), 'daily', 'qsss_daily_refresh' );
		}
	}

	/** Just after midnight: re-save pages that show date-based lists so page caches start fresh. */
	public static function daily_refresh() {
		global $wpdb;
		// 20 Dec 2026: page list remembered 12 h (no full-text scan on every save), and the pages are
		// purged from LiteSpeed instead of re-saved (a re-save set off more purges and hooks).
		$ids = get_transient( 'qsss_list_pages' );
		if ( ! is_array( $ids ) ) {
			$ids = array_map( 'intval', (array) $wpdb->get_col( "SELECT ID FROM {$wpdb->posts} WHERE post_status='publish' AND post_type IN ('post','page') AND ( post_content LIKE '%[qs\\_upcoming\\_events%' OR post_content LIKE '%[qs\\_exam\\_calendar%' OR post_content LIKE '%[qs\\_active\\_jobs%' ) LIMIT 10" ) );
			set_transient( 'qsss_list_pages', $ids, 12 * HOUR_IN_SECONDS );
		}
		foreach ( $ids as $id ) { clean_post_cache( (int) $id ); do_action( 'qsss_purge_page', (int) $id ); do_action( 'litespeed_purge_post', (int) $id ); }
	}

	/** "Refresh now": re-read the latest posts, rebuild the lists and clear cached copies of the pages. */
	public static function refresh_all() {
		global $wpdb;
		QSSS_Indexer::build_file( 200 );
		$wpdb->query( "DELETE FROM {$wpdb->options} WHERE option_name LIKE '\_transient\_qsss\_events\_%' OR option_name LIKE '\_transient\_timeout\_qsss\_events\_%'" );
		self::daily_refresh();
		update_option( 'qsss_events_refreshed', time(), false );
	}

	public static function refresh_url() {
		return wp_nonce_url( admin_url( 'admin-post.php?action=qsss_events_refresh' ), 'qsss_events_refresh' );
	}

	public static function handle_refresh() {
		if ( ! current_user_can( 'edit_posts' ) ) { wp_die( 'No permission' ); }
		check_admin_referer( 'qsss_events_refresh' );
		self::refresh_all();
		$back = wp_get_referer();
		if ( ! $back || false !== strpos( $back, 'admin-post.php' ) ) { $back = admin_url( 'index.php?page=qs-upcoming-events' ); }
		wp_safe_redirect( add_query_arg( 'qsss_refreshed', 1, $back ) );
		exit;
	}

	public static function refreshed_notice() {
		if ( empty( $_GET['qsss_refreshed'] ) || ! current_user_can( 'edit_posts' ) ) { return; }
		echo '<div class="notice notice-success is-dismissible"><p><strong>Updated.</strong> Upcoming Events, Active Govt Jobs, Exam Calendar and the search now include all changes made so far today.</p></div>';
	}

	public static function admin_bar( $bar ) {
		if ( ! current_user_can( 'edit_posts' ) || ! is_admin_bar_showing() ) { return; }
		$bar->add_node( array(
			'id'    => 'qsss-refresh',
			'title' => '<span class="ab-icon dashicons dashicons-update" style="top:2px"></span>Refresh events',
			'href'  => self::refresh_url(),
			'meta'  => array( 'title' => 'Update Upcoming Events, Active Jobs, Exam Calendar and search with today\'s changes' ),
		) );
	}

	private static function refresh_button() {
		$t = get_option( 'qsss_events_refreshed' );
		return '<a class="button button-primary" href="' . esc_url( self::refresh_url() ) . '"><span class="dashicons dashicons-update" style="vertical-align:middle;margin-top:-2px"></span> Refresh now</a>'
			. ' <span style="color:#646970">' . ( $t ? 'Last refreshed ' . esc_html( human_time_diff( $t ) ) . ' ago' : 'Refreshes by itself every night' ) . ' · happens automatically when you publish or update a post</span>';
	}

	public static function assets() {
		$v = QSSS_VER . '.' . filemtime( QSSS_DIR . 'assets/qsss-events.js' );
		wp_register_script( 'qsss-events', QSSS_URL . 'assets/qsss-events.js', array(), $v, array( 'in_footer' => true, 'strategy' => 'defer' ) );
		if ( is_singular() ) {
			$p = get_post();
			if ( $p && has_shortcode( $p->post_content, 'qs_upcoming_events' ) ) { wp_enqueue_style( 'qsss-active' ); }
		}
	}

	/** Public labels (shorter, candidate-friendly). */
	private static $pub = array(
		'last' => 'Last date', 'late' => 'Last date (late fee)', 'start' => 'Apply starts', 'exam' => 'Exam',
		'admit' => 'Admit card', 'key' => 'Answer key', 'correction' => 'Correction', 'result' => 'Result',
		'interview' => 'Interview / DV / physical', 'notice' => 'Notification', 'other' => 'Update',
	);

	public static function shortcode() {
		wp_enqueue_style( 'qsss-active' );
		wp_enqueue_script( 'qsss-events' );
		$today = wp_date( 'Y-m-d' );
		$all   = self::collect( 14 );
		$cnt   = array( 'all' => 0, 'last' => 0, 'exam' => 0, 'admit' => 0 );
		$types = array();
		foreach ( $all as $e ) {
			if ( $e['d'] > self::shift( $today, self::DAYS - 1 ) ) { continue; }
			$cnt['all']++;
			if ( in_array( $e['t'], array( 'last', 'late' ), true ) ) { $cnt['last']++; }
			if ( 'exam' === $e['t'] ) { $cnt['exam']++; }
			if ( 'admit' === $e['t'] ) { $cnt['admit']++; }
			$types[ $e['t'] ] = 1;
		}
		$chips = array( 'all' => 'All', 'last' => 'Last dates', 'start' => 'Apply starts', 'exam' => 'Exams', 'admit' => 'Admit cards', 'key' => 'Answer keys', 'result' => 'Results', 'correction' => 'Corrections', 'interview' => 'Interview / physical' );
		ob_start();
		?>
<div class="qsaj qsev-pub" id="qsev" data-cfg="<?php echo esc_attr( wp_json_encode( array( 'today' => $today, 'days' => self::DAYS ) ) ); ?>">
	<div class="qsaj-stats qsec-stats">
		<button type="button" class="qsaj-stat" data-f="all"><b data-c="all"><?php echo (int) $cnt['all']; ?></b><span>Events in next <?php echo (int) self::DAYS; ?> days</span></button>
		<button type="button" class="qsaj-stat red" data-f="last"><b data-c="last"><?php echo (int) $cnt['last']; ?></b><span>Application last dates</span></button>
		<button type="button" class="qsaj-stat amber" data-f="exam"><b data-c="exam"><?php echo (int) $cnt['exam']; ?></b><span>Exams</span></button>
		<button type="button" class="qsaj-stat green" data-f="admit"><b data-c="admit"><?php echo (int) $cnt['admit']; ?></b><span>Admit cards</span></button>
	</div>
	<div class="qsaj-bar">
		<div class="qsaj-search">
			<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
			<label class="qsaj-sr" for="qsev-q">Search events</label>
			<input type="search" id="qsev-q" placeholder="Search recruitment, exam or board… (e.g. HSSC, Railway, Police)" autocomplete="off">
		</div>
		<div class="qsaj-row">
			<div class="qsaj-chips qsev-chips" role="group" aria-label="Event type">
				<?php foreach ( $chips as $k => $lab ) : if ( 'all' !== $k && 'last' !== $k && empty( $types[ $k ] ) ) { continue; } ?>
					<button type="button" class="<?php echo 'all' === $k ? 'on' : ''; ?>" data-f="<?php echo esc_attr( $k ); ?>"><?php echo esc_html( $lab ); ?></button>
				<?php endforeach; ?>
			</div>
		</div>
	</div>
	<p class="qsaj-count" aria-live="polite">Showing <b><?php echo (int) $cnt['all']; ?></b> events, day by day</p>
	<div class="qsaj-list">
	<?php
	for ( $i = 0; $i < 14; $i++ ) {
		$day  = self::shift( $today, $i );
		$list = array_values( array_filter( $all, function ( $e ) use ( $day ) { return $e['d'] === $day; } ) );
		$col  = $i <= 1 ? 'red' : ( $i <= 6 ? 'amber' : 'green' );
		$lab  = 0 === $i ? 'Today' : ( 1 === $i ? 'Tomorrow' : 'In ' . $i . ' days' );
		printf( '<section class="qsaj-g u-%s" data-d="%s"%s><h3 class="qsaj-gh"><span class="qsaj-date">%s</span><span class="qsaj-left %s">%s</span></h3><ul>',
			esc_attr( $col ), esc_attr( $day ), $i >= self::DAYS ? ' hidden data-later="1"' : '', esc_html( gmdate( 'D, j M Y', strtotime( $day . ' 12:00 UTC' ) ) ), esc_attr( $col ), esc_html( $lab ) );
		if ( ! $list ) { echo '<li class="qsaj-it qsev-none" data-t="none"><div class="qsec-card"><span class="qsaj-org">No events on this day.</span></div></li>'; }
		foreach ( $list as $e ) {
			$c     = isset( self::$types[ $e['t'] ] ) ? self::$types[ $e['t'] ] : self::$types['other'];
			$ft    = 'late' === $e['t'] ? 'last' : $e['t'];
			$tag   = '<span class="qsaj-m" style="background:' . esc_attr( $c[2] ) . ';color:' . esc_attr( $c[1] ) . ';font-weight:700">' . esc_html( self::$pub[ $e['t'] ] ) . '</span>';
			$det   = trim( preg_replace( '/^(last date to apply|online application starts|exam)$/i', '', $e['x'] ) );
			$meta  = $tag . ( $det ? '<span class="qsaj-m">' . esc_html( $det ) . '</span>' : '' );
			$x     = strtolower( $e['p']['name'] . ' ' . $e['p']['title'] . ' ' . $e['x'] . ' ' . $c[0] );
			$attrs = 'class="qsaj-it" data-t="' . esc_attr( $ft ) . '" data-x="' . esc_attr( $x ) . '"';
			$inner = '<span class="qsaj-name">' . esc_html( $e['p']['name'] ) . '</span><span class="qsaj-meta">' . $meta . '</span>';
			if ( $e['p']['url'] ) {
				echo '<li ' . $attrs . '><a href="' . esc_url( $e['p']['url'] ) . '">' . $inner . '<span class="qsaj-go" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M9 6l6 6-6 6"/></svg></span></a></li>'; // phpcs:ignore
			} else {
				echo '<li ' . $attrs . '><div class="qsec-card">' . $inner . '</div></li>'; // phpcs:ignore
			}
		}
		echo '</ul></section>';
	}
	?>
	</div>
	<div class="qsaj-empty" hidden>No events match. <button type="button" data-f="reset">Clear filters</button></div>
	<p class="qsaj-foot">See all open forms on <a href="<?php echo esc_url( home_url( '/active-govt-jobs/' ) ); ?>">Active Govt Jobs →</a> and all exam dates on the <a href="<?php echo esc_url( home_url( '/govt-jobs-exam-calendar/' ) ); ?>">Exam Calendar →</a></p>
</div>
		<?php
		return trim( ob_get_clean() );
	}

	public static function menu() {
		add_dashboard_page( 'Upcoming Events', 'Upcoming Events', 'edit_posts', 'qs-upcoming-events', array( __CLASS__, 'page' ) );
	}

	/* ================================================================ data */

	private static function shift( $d, $n ) { return gmdate( 'Y-m-d', strtotime( $d . ' 12:00:00 UTC' ) + $n * DAY_IN_SECONDS ); }

	public static function collect( $days = self::DAYS ) {
		$today = wp_date( 'Y-m-d' );
		$until = self::shift( $today, $days - 1 );
		$meta  = get_option( 'qsss_index_meta' );
		$ckey  = 'qsss_events_' . md5( 'imp2' . QSSS_VER . $days . $today . '|' . ( $meta ? $meta['time'] : 0 ) . '|' . md5( wp_json_encode( get_option( QSSS_Exam::ROWS ) ) ) );
		$cached = get_transient( $ckey );
		if ( is_array( $cached ) ) { return $cached; }

		$u    = QSSS_Indexer::upload_dir();
		$file = $u['dir'] . '/index.json';
		$d    = file_exists( $file ) ? json_decode( file_get_contents( $file ), true ) : null;
		$ev   = array();
		$add  = function ( $date, $type, $post, $detail, $tm = '' ) use ( &$ev, $today, $until ) {
			if ( ! $date || $date < $today || $date > $until ) { return; }
			$ev[] = array( 'd' => $date, 't' => $type, 'p' => $post, 'x' => $detail, 'tm' => $tm );
		};

		if ( $d ) {
			$home = $d['home'];
			$cats = array(); foreach ( $d['cats'] as $c ) { $cats[ $c[0] ] = $c[1]; }
			$job  = (int) $d['job'];
			$byId = array();
			foreach ( $d['p'] as $r ) {
				$cat  = ''; foreach ( $r[4] as $c ) { if ( isset( $cats[ $c ] ) ) { $cat = $cats[ $c ]; break; } }
				$post = array( 'id' => $r[0], 'title' => $r[1], 'name' => isset( $r[20] ) && $r[20] ? $r[20] : $r[1], 'url' => ( preg_match( '#^https?://#', $r[2] ) ? $r[2] : $home . $r[2] ), 'cat' => $cat, 'job' => in_array( $job, $r[4], true ) );
				$rc = array_map( 'intval', $r[4] );
				$post['sc'] = QSSS_Active::score( array( 'title' => $r[1], 'org' => $r[5], 'pn' => $r[6], 'vac' => $r[13], 'cats' => $rc, 'type' => in_array( 13, $rc, true ) ? 'admission' : ( in_array( 11, $rc, true ) ? 'govt-scheme' : 'latest-jobs' ) ) );
				$byId[ $r[0] ] = $post;
				// apply start / last dates only for forms (same categories as the Active Jobs page)
				if ( ! array_intersect( $r[4], isset( $d['act'] ) ? $d['act'] : array( $job ) ) ) { continue; }
				if ( $r[14] ) { $add( $r[14], 'start', $post, 'Online application starts' ); }
				if ( ! empty( $r[21] ) ) {
					foreach ( $r[21] as $t ) { $add( $t[0], 'last', $post + array( 'tag' => $t[1] ), 'Last date – ' . $t[1] ); }
				} elseif ( $r[15] ) {
					$add( $r[15], 'last', $post, 'Last date to apply' );
				}
				if ( ! empty( $r[18] ) ) { $add( $r[18], 'late', $post, 'Last date with late fee' ); }
			}
			// other dated rows from each post (admit card, exam, answer key, correction …)
			foreach ( array_chunk( array_keys( $byId ), 300 ) as $chunk ) {
				update_meta_cache( 'post', $chunk );
				foreach ( $chunk as $id ) {
					$m = get_post_meta( $id, QSSS_Indexer::META, true );
					if ( empty( $m['ev'] ) ) { continue; }
					foreach ( $m['ev'] as $e ) {
						if ( in_array( $e[3], array( 'start', 'last', 'late', 'notice' ), true ) ) { continue; }
						// rows that repeat information shown elsewhere, or aren't events
						if ( preg_match( '/\bage\b|cut ?-?off date|crucial date|fee|policy|apply|application|registration|class [ivx]+\b|employment news|published|online form|form link|\blink\b|website|download|pdf/i', $e[2] ) && 'other' === $e[3] ) { continue; }
						$end = $e[1] ? $e[1] : $e[0];
						if ( $end < $today || $e[0] > $until ) { continue; }
						if ( $e[1] ) {
							$add( $e[0], $e[3], $byId[ $id ], $e[2] . ' (starts)', isset( $e[5] ) ? $e[5] : '' );
							$add( $e[1], $e[3], $byId[ $id ], $e[2] . ' (last day)', isset( $e[4] ) ? $e[4] : '' );
						} else {
							$add( $e[0], $e[3], $byId[ $id ], $e[2], isset( $e[4] ) ? $e[4] : '' );
						}
					}
				}
				wp_cache_delete_multiple( $chunk, 'post_meta' );
			}
		}
		// Exam Calendar rows
		foreach ( QSSS_Exam::rows() as $r ) {
			if ( ! $r['sd'] ) { continue; }
			$post = array( 'id' => 0, 'title' => $r['name'], 'name' => $r['name'] . ( $r['board'] ? ' (' . $r['board'] . ')' : '' ), 'url' => $r['link'], 'cat' => 'Exam Calendar', 'job' => false );
			$post['sc'] = QSSS_Active::score( array( 'title' => $r['name'] . ' ' . $r['board'], 'org' => '', 'pn' => '', 'vac' => 0, 'cats' => array(), 'type' => 'latest-jobs' ) );
			$note   = trim( preg_replace( '/^from,?\s*/i', '', $r['note'] ) );
			$detail = 'Exam' . ( $note ? ' (' . $note . ')' : '' );
			if ( ! empty( $r['dt'] ) ) {
				// several separate days, e.g. "21 & 23 Nov 2026": show on the first and last
				$add( $r['sd'], 'exam', $post + array( 'cal' => 1 ), $detail . ' – dates: ' . $r['dt'] );
				if ( $r['ed'] ) { $add( $r['ed'], 'exam', $post + array( 'cal' => 1 ), $detail . ' – dates: ' . $r['dt'] ); }
			} elseif ( $r['ed'] ) {
				$add( $r['sd'], 'exam', $post + array( 'cal' => 1 ), $detail . ' – starts (till ' . gmdate( 'j M', strtotime( $r['ed'] . ' 12:00 UTC' ) ) . ')' );
				$add( $r['ed'], 'exam', $post + array( 'cal' => 1 ), $detail . ' – last day' );
			} else {
				$add( $r['sd'], 'exam', $post + array( 'cal' => 1 ), ( 0 === stripos( $r['note'], 'from' ) ? 'Exam starts' . ( $note ? ' (' . $note . ')' : '' ) : $detail ) );
			}
		}

		$order = array_flip( array_keys( self::$types ) );
		usort( $ev, function ( $a, $b ) use ( $order ) {
			$sa = isset( $a['p']['sc'] ) ? $a['p']['sc'] : 0; $sb = isset( $b['p']['sc'] ) ? $b['p']['sc'] : 0;
			return strcmp( $a['d'], $b['d'] ) ?: ( $order[ $a['t'] ] - $order[ $b['t'] ] ) ?: ( $sb <=> $sa ) ?: strcmp( $a['p']['name'], $b['p']['name'] );
		} );
		// one event per post + type + day (several rows like "Exam Date" and "CBT Exam Date" collapse)
		$seen = array(); $out = array(); $calDay = array();
		$postDay = array(); // post + day pairs that already have a real event
		foreach ( $ev as $e ) {
			if ( ! empty( $e['p']['cal'] ) ) { $calDay[ $e['d'] ][] = self::words( $e['p']['name'] ); }
			if ( 'other' !== $e['t'] && ! empty( $e['p']['id'] ) ) { $postDay[ $e['d'] . '|' . $e['p']['id'] ] = 1; }
		}
		foreach ( $ev as $e ) {
			$k = $e['d'] . '|' . $e['t'] . '|' . ( $e['p']['id'] ? $e['p']['id'] : $e['p']['name'] ) . ( isset( $e['p']['tag'] ) ? '|' . $e['p']['tag'] : '' );
			if ( isset( $seen[ $k ] ) ) {
				// keep the clock time if the row we drop has one and the one we keep doesn't
				// (e.g. "Objection Window 04.12 to 07.12" + "Objection Window Opens 04.12 (10:00 AM)")
				if ( ! empty( $e['tm'] ) && empty( $out[ $seen[ $k ] ]['tm'] ) ) { $out[ $seen[ $k ] ]['tm'] = $e['tm']; }
				continue;
			}
			// a plain "Update" row for a post that already has an event that day (e.g. "Online Form" next to "Apply starts") adds nothing
			if ( 'other' === $e['t'] && ! empty( $e['p']['id'] ) && isset( $postDay[ $e['d'] . '|' . $e['p']['id'] ] ) ) { continue; }
			// an exam that the Exam Calendar already lists for that day is shown once (the calendar row)
			if ( 'exam' === $e['t'] && empty( $e['p']['cal'] ) && ! empty( $calDay[ $e['d'] ] ) ) {
				$pw = self::words( $e['p']['title'] );
				$dup = false;
				foreach ( $calDay[ $e['d'] ] as $cw ) { if ( count( array_intersect( $pw, $cw ) ) >= 1 ) { $dup = true; break; } }
				if ( $dup ) {
					// the calendar row has no time: give it this post's time
					if ( ! empty( $e['tm'] ) ) {
						foreach ( $out as $oi => $o ) {
							if ( $o['d'] === $e['d'] && ! empty( $o['p']['cal'] ) && empty( $o['tm'] ) && array_intersect( $pw, self::words( $o['p']['name'] ) ) ) { $out[ $oi ]['tm'] = $e['tm']; }
						}
					}
					continue;
				}
			}
			$seen[ $k ] = count( $out ); $out[] = $e;
		}
		set_transient( $ckey, $out, 6 * HOUR_IN_SECONDS );
		return $out;
	}

	private static function words( $s ) {
		$generic = array( 'exam', 'exams', 'date', 'admit', 'card', 'recruitment', 'result', 'answer', 'key', 'written', 'test', 'mains', 'prelims', 'main', 'the', 'and', 'for', 'of', 'out', 'download', 'check', 'posts', 'post', 'various', 'junior', 'senior', 'assistant', 'officer', 'grade', 'level', 'online', 'police', 'constable', 'new', 'released', 'link', 'live', 'city', 'slip', 'intimation', 'notification', 'calendar' );
		$s = strtolower( preg_replace( '/[^a-z0-9 ]+/i', ' ', $s ) );
		return array_values( array_diff( array_filter( explode( ' ', $s ), function ( $w ) { return strlen( $w ) > 2 && ! preg_match( '/^(19|20)\d\d$/', $w ); } ), $generic ) );
	}

	/** Short name for copy messages: no year, no "Recruitment" / "Notification" filler. */
	private static function short( $s ) {
		$s = preg_replace( '/\\s+(on|from)\\s+\\d.*$/u', '', $s );                         // "... Walk-in on 17 & 18 December in Pune"
		$s = preg_replace( '/(?<![\\/\\d-])\\b(19|20)\\d\\d(\\s*[-–]\\s*(19|20)?\\d\\d)?\\b/u', '', $s ); // years, but not "01/2027" or "CEN 07/2026"
		$s = preg_replace( '/\\b(Recruitment|Notification|Bharti|Vacancy|Detailed|Out|Released)\\b/iu', '', $s );
		$s = preg_replace( '/\\(\\s*\\)/u', '', $s );
		$s = preg_replace( '/\\s+([,):])/u', '$1', $s );
		return trim( preg_replace( '/\\s{2,}/u', ' ', $s ), " \t-–:,|" );
	}

	/** Short detail for copy messages. */
	private static function sdet( $x ) {
		$x = preg_replace( '/^Exam\s*[–-]\s*/u', '', $x );
		$x = preg_replace( '/\b(Final\s+)?(Answer Key|Admit Card|Result)\b\s*|\bWindow\b\s*/iu', '', $x );
		$x = str_replace( array( '(starts)', '(last day)' ), array( 'starts', 'last day' ), $x );
		$x = trim( preg_replace( '/\s{2,}/u', ' ', $x ), " \t-–:" );
		if ( mb_strlen( $x ) > 45 ) { $x = preg_replace( '/\s+\S*$/u', '', mb_substr( $x, 0, 45 ) ) . '…'; }
		return $x;
	}

	/** WhatsApp / Telegram last-date reminder in the site's usual format. */
	public static function reminder( $events, $date ) {
		$names = array();
		foreach ( $events as $e ) {
			// every last date shown in events: jobs, admissions, govt schemes, late-fee last dates
			if ( $e['d'] !== $date || ! in_array( $e['t'], array( 'last', 'late' ), true ) ) { continue; }
			$n = self::short( $e['p']['name'] ) . ( ! empty( $e['p']['tag'] ) ? ' (' . $e['p']['tag'] . ')' : '' ) . ( 'late' === $e['t'] ? ' (लेट फीस के साथ)' : '' );
			$names[ $n ] = 1;
		}
		if ( ! $names ) { return ''; }
		$keys  = array( '1️⃣', '2️⃣', '3️⃣', '4️⃣', '5️⃣', '6️⃣', '7️⃣', '8️⃣', '9️⃣', '🔟' );
		$lines = array();
		$lines[] = '🚨 APPLY LAST DATE TODAY – ' . gmdate( 'd.m.Y', strtotime( $date . ' 12:00 UTC' ) );
		$lines[] = '⚠️ आज इन ' . count( $names ) . ' फॉर्म (भर्ती / एडमिशन / योजना) के आवेदन की अंतिम तिथि है:';
		$i = 0;
		foreach ( array_keys( $names ) as $n ) {
			$lines[] = ( isset( $keys[ $i ] ) ? $keys[ $i ] : ( $i + 1 ) . '.' ) . ' ' . $n;
			$i++;
		}
		$lines[] = '📌 सभी Latest Government Jobs की Date-wise List यहां देखें 👇';
		$lines[] = '🔗 ' . home_url( '/active-govt-jobs/' );
		$lines[] = '📢 आज ही आवेदन करें और दोस्तों के साथ शेयर करें!';
		return implode( "\n", $lines );
	}

	/** 1 -> 1️⃣, 10 -> 🔟, 12 -> 1️⃣2️⃣ */
	private static function num( $n ) {
		if ( 10 === $n ) { return '🔟'; }
		$out = '';
		foreach ( str_split( (string) $n ) as $d ) { $out .= $d . "\u{FE0F}\u{20E3}"; }
		return $out;
	}

	/** WhatsApp / Telegram message with every event of the day, grouped by type. */
	public static function reminder_all( $events, $date ) {
		$groups = array(
			'last'       => '⏰ आवेदन की अंतिम तिथि (Last Date)',
			'late'       => '💸 लेट फीस के साथ अंतिम तिथि (Late Fee)',
			'start'      => '🆕 आवेदन शुरू (Apply Starts)',
			'exam'       => '📝 परीक्षा (Exam)',
			'admit'      => '🎫 एडमिट कार्ड / सिटी स्लिप (Admit Card)',
			'key'        => '🔑 आंसर की / आपत्ति (Answer Key)',
			'correction' => '✏️ फॉर्म करेक्शन (Correction Window)',
			'result'     => '📊 रिजल्ट / मेरिट (Result)',
			'interview'  => '🧾 इंटरव्यू / DV / फिजिकल (Interview / DV / Physical)',
			'other'      => '📢 अन्य अपडेट (Other Updates)',
		);
		$by = array();
		$total = 0;
		foreach ( $events as $e ) {
			if ( $e['d'] !== $date ) { continue; }
			$t = isset( $groups[ $e['t'] ] ) ? $e['t'] : 'other';
			$n = self::short( $e['p']['name'] ) . ( ! empty( $e['p']['tag'] ) ? ' (' . $e['p']['tag'] . ')' : '' );
			// the section heading already names the stage: "SSC CPO Answer Key" under Answer Key -> "SSC CPO"
			$strip = array( 'key' => '(Final\s+)?Answer Key', 'admit' => 'Admit Card|Exam City( Slip)?|City Slip', 'result' => '(Final\s+)?Result' );
			if ( isset( $strip[ $t ] ) ) { $n2 = trim( preg_replace( '/\s{2,}/u', ' ', preg_replace( '/\b(' . $strip[ $t ] . ')\b/iu', '', $n ) ) ); if ( mb_strlen( $n2 ) > 3 ) { $n = $n2; } }
			// add the detail when it says something the type heading doesn't (e.g. "starts", "last day", the stage)
			$x = trim( (string) $e['x'] );
			if ( $x && ! preg_match( '/^(last date( to apply)?|online application starts|last date with late fee|exam|admit card|answer key|result)$/i', $x ) && false === stripos( $n, $x ) ) {
				$sx = self::sdet( $x ); if ( '' !== $sx ) { $n .= ' – ' . $sx; }
			}
			if ( isset( $by[ $t ][ $n ] ) ) { continue; }
			$by[ $t ][ $n ] = 1;
			$total++;
		}
		if ( ! $total ) { return ''; }
		$lines   = array();
		$lines[] = '📅 आज के सरकारी नौकरी अपडेट – ' . gmdate( 'd.m.Y', strtotime( $date . ' 12:00 UTC' ) );
		$lines[] = '👉 आज के सभी ' . $total . ' जरूरी इवेंट्स:';
		foreach ( $groups as $t => $head ) {
			if ( empty( $by[ $t ] ) ) { continue; }
			$lines[] = '';
			$lines[] = $head;
			$i = 1;
			foreach ( array_keys( $by[ $t ] ) as $n ) { $lines[] = self::num( $i++ ) . ' ' . $n; }
		}
		$lines[] = '';
		$lines[] = '📌 अगले 10 दिनों के सभी इवेंट्स यहां देखें 👇';
		$lines[] = '🔗 ' . home_url( '/upcoming-events/' );
		$lines[] = '📢 दोस्तों के साथ शेयर करें!';
		return implode( "\n", $lines );
	}

	/* ================================================================ dashboard widget */

	public static function widget() {
		if ( ! current_user_can( 'edit_posts' ) ) { return; }
		wp_add_dashboard_widget( 'qsss_events_widget', 'QuickSarkari – Today & next days', array( __CLASS__, 'render_widget' ) );
		// put it at the top of the dashboard
		global $wp_meta_boxes;
		$w = $wp_meta_boxes['dashboard']['normal']['core'];
		$mine = array( 'qsss_events_widget' => $w['qsss_events_widget'] );
		unset( $w['qsss_events_widget'] );
		$wp_meta_boxes['dashboard']['normal']['core'] = array_merge( $mine, $w );
	}

	public static function render_widget() {
		$ev    = self::collect();
		$today = wp_date( 'Y-m-d' );
		$tom   = self::shift( $today, 1 );
		foreach ( array( $today => 'Today', $tom => 'Tomorrow' ) as $day => $lab ) {
			$list = array_values( array_filter( $ev, function ( $e ) use ( $day ) { return $e['d'] === $day; } ) );
			$cnt  = array();
			foreach ( $list as $e ) { $cnt[ $e['t'] ] = isset( $cnt[ $e['t'] ] ) ? $cnt[ $e['t'] ] + 1 : 1; }
			echo '<h3 style="margin:8px 0 6px;font-size:14px">' . esc_html( $lab . ' – ' . wp_date( 'D, j M', strtotime( $day . ' 12:00 UTC' ) ) ) . ' <span style="color:#646970;font-weight:400">(' . count( $list ) . ' events)</span></h3>';
			if ( ! $list ) { echo '<p style="margin:0 0 8px;color:#646970">Nothing found.</p>'; continue; }
			echo '<p style="margin:0 0 6px">';
			foreach ( $cnt as $t => $n ) { echo self::badge( $t, $n ) . ' '; } // phpcs:ignore
			echo '</p><ul style="margin:0 0 10px">';
			foreach ( array_slice( $list, 0, 8 ) as $e ) {
				echo '<li style="margin:3px 0">' . self::badge( $e['t'] ) . ' ' . self::link( $e ) . ' <span style="color:#646970">– ' . esc_html( $e['x'] ) . '</span></li>'; // phpcs:ignore
			}
			if ( count( $list ) > 8 ) { echo '<li style="color:#646970">+ ' . ( count( $list ) - 8 ) . ' more</li>'; }
			echo '</ul>';
		}
		echo '<p><a class="button" href="' . esc_url( admin_url( 'index.php?page=qs-upcoming-events' ) ) . '">See all events for the next ' . (int) self::DAYS . ' days</a></p>';
		echo '<p>' . self::refresh_button() . '</p>'; // phpcs:ignore
	}

	private static function badge( $t, $n = null ) {
		$c = isset( self::$types[ $t ] ) ? self::$types[ $t ] : self::$types['other'];
		return '<span style="display:inline-block;font-size:11px;font-weight:600;padding:1px 7px;border-radius:10px;color:' . $c[1] . ';background:' . $c[2] . '">' . esc_html( $c[0] ) . ( null !== $n ? ' · ' . (int) $n : '' ) . '</span>';
	}

	private static function link( $e ) {
		$name = esc_html( $e['p']['name'] );
		$out  = $e['p']['url'] ? '<a href="' . esc_url( $e['p']['url'] ) . '" target="_blank"><strong>' . $name . '</strong></a>' : '<strong>' . $name . '</strong>';
		if ( ! empty( $e['p']['id'] ) ) { $out .= ' <a href="' . esc_url( get_edit_post_link( $e['p']['id'] ) ) . '" style="font-size:11px">edit</a>'; }
		return $out;
	}

	/* ================================================================ full page */

	public static function page() {
		$ev    = self::collect();
		$today = wp_date( 'Y-m-d' );
		?>
		<div class="wrap qsev">
			<h1>Upcoming Events – next <?php echo (int) self::DAYS; ?> days</h1>
			<p>Built from your posts' Important Dates tables and the Exam Calendar. It moves forward by itself every day at midnight. To correct a date, edit the post (or its Smart Search data box) or the Exam Calendar.</p>
			<p><?php echo self::refresh_button(); // phpcs:ignore ?> <span style="color:#646970">– use it after adding or changing posts, so the public pages show the changes straight away.</span></p>
			<p class="qsev-filter"><strong>Show:</strong>
				<?php foreach ( self::$types as $t => $c ) : ?>
					<label style="margin-right:10px;white-space:nowrap"><input type="checkbox" value="<?php echo esc_attr( $t ); ?>" checked> <?php echo self::badge( $t ); // phpcs:ignore ?></label>
				<?php endforeach; ?>
			</p>
			<?php
			for ( $i = 0; $i < self::DAYS; $i++ ) {
				$day  = self::shift( $today, $i );
				$list = array_values( array_filter( $ev, function ( $e ) use ( $day ) { return $e['d'] === $day; } ) );
				$lab  = 0 === $i ? 'Today' : ( 1 === $i ? 'Tomorrow' : 'In ' . $i . ' days' );
				echo '<div class="card qsev-day" style="max-width:1100px;margin-top:14px">';
				echo '<h2 style="margin:0 0 8px;display:flex;justify-content:space-between;align-items:center"><span>' . esc_html( wp_date( 'l, j F Y', strtotime( $day . ' 12:00 UTC' ) ) ) . '</span><span style="font-size:13px;font-weight:600;color:#fff;background:' . ( $i <= 1 ? '#c62828' : '#022E54' ) . ';padding:3px 10px;border-radius:12px">' . esc_html( $lab ) . ' · ' . count( $list ) . ' events</span></h2>';
				if ( ! $list ) { echo '<p style="color:#646970">No events found for this day.</p></div>'; continue; }
				echo '<table class="widefat striped"><tbody>';
				foreach ( $list as $e ) {
					echo '<tr data-t="' . esc_attr( $e['t'] ) . '"><td style="width:190px">' . self::badge( $e['t'] ) . '</td><td>' . self::link( $e ) . '<br><span style="color:#646970">' . esc_html( $e['x'] ) . ( $e['p']['cat'] ? ' · ' . esc_html( $e['p']['cat'] ) : '' ) . '</span></td></tr>'; // phpcs:ignore
				}
				echo '</tbody></table>';
				$msg = self::reminder( $ev, $day );
				if ( $msg ) {
					echo '<details style="margin-top:10px"' . ( 0 === $i ? ' open' : '' ) . '><summary style="cursor:pointer;font-weight:600">WhatsApp / Telegram last-date message for this day</summary>';
					echo '<textarea readonly rows="' . ( substr_count( $msg, "\n" ) + 2 ) . '" style="width:100%;max-width:640px;margin-top:6px;font-family:inherit">' . esc_textarea( $msg ) . '</textarea><br><button type="button" class="button qsev-copy">Copy message</button></details>';
				}
				$all = self::reminder_all( $ev, $day );
				if ( $all ) {
					echo '<details style="margin-top:10px"' . ( 0 === $i ? ' open' : '' ) . '><summary style="cursor:pointer;font-weight:600">WhatsApp / Telegram message with ALL events of this day</summary>';
					echo '<textarea readonly rows="' . min( 40, substr_count( $all, "\n" ) + 2 ) . '" style="width:100%;max-width:640px;margin-top:6px;font-family:inherit">' . esc_textarea( $all ) . '</textarea><br><button type="button" class="button qsev-copy">Copy message</button></details>';
				}
				echo '</div>';
			}
			?>
		</div>
		<script>
		(function(){
			var boxes=document.querySelectorAll('.qsev-filter input');
			function apply(){ var on={}; boxes.forEach(function(b){on[b.value]=b.checked;}); document.querySelectorAll('.qsev tr[data-t]').forEach(function(r){ r.style.display=on[r.getAttribute('data-t')]?'':'none'; }); }
			boxes.forEach(function(b){ b.addEventListener('change',apply); });
			document.querySelectorAll('.qsev-copy').forEach(function(btn){ btn.addEventListener('click',function(){ var t=btn.parentNode.querySelector('textarea'); t.select(); (navigator.clipboard?navigator.clipboard.writeText(t.value):Promise.reject()).catch(function(){document.execCommand('copy');}); btn.textContent='Copied ✓'; setTimeout(function(){btn.textContent='Copy message';},1500); }); });
		})();
		</script>
		<?php
	}
}
