/**
 * QS Exam Hubs (hub-and-spoke)
 * - Each recurring exam = one post tag with term meta qs_kind=exam, qs_board=<group>, qs_hub=<hub page ID>.
 *   Each board = post tag (slug <group>-board) with qs_kind=board, qs_hub=<board hub page ID>.
 * - Posts of an exam get a stage strip after the intro, linking all stages + the exam hub.
 * - Shortcodes: [qs_exam_hub tag="ssc-cgl"], [qs_board_hub board="ssc-board"], [qs_exams_index].
 * - Rank Math breadcrumbs: Home > Board hub > Exam hub > Post.
 * - Tag archives: 301 to the hub when one exists, otherwise noindex. Tags hidden from post footers.
 * - Admin REST qs/v1/exam-tag: add/remove tags WITHOUT changing the post's modified date.
 * - Cache: when a tagged post is published/updated, sibling posts and hubs are purged (QuickSarkari Cache).
 */

add_action( 'init', function () {
	$cap = function () { return current_user_can( 'manage_categories' ); };
	register_term_meta( 'post_tag', 'qs_kind', array( 'type' => 'string', 'single' => true, 'show_in_rest' => true, 'auth_callback' => $cap ) );
	register_term_meta( 'post_tag', 'qs_board', array( 'type' => 'string', 'single' => true, 'show_in_rest' => true, 'auth_callback' => $cap ) );
	register_term_meta( 'post_tag', 'qs_hub', array( 'type' => 'integer', 'single' => true, 'show_in_rest' => true, 'auth_callback' => $cap ) );
	register_post_meta( 'page', 'qs_hub_term', array( 'type' => 'string', 'single' => true, 'show_in_rest' => true, 'auth_callback' => function () { return current_user_can( 'edit_pages' ); } ) );
} );

function qs_eh_group_labels() {
	return array(
		'hssc' => 'Haryana (HSSC)', 'ssc' => 'SSC', 'rrb' => 'Railway (RRB)', 'upsc' => 'UPSC', 'upsssc' => 'UPSSSC',
		'ibps' => 'IBPS', 'sbi' => 'SBI', 'banking' => 'Banking (RBI)', 'teaching' => 'Teaching Exams', 'police' => 'Police Exams',
		'dsssb' => 'DSSSB', 'psssb' => 'Punjab (PSSSB)', 'rssb' => 'Rajasthan (RSSB)', 'defence' => 'Defence', 'central' => 'Central Govt',
		'entrance' => 'Entrance Exams',
	);
}

function qs_eh_terms( $post_id, $kind ) {
	$out   = array();
	$terms = get_the_terms( $post_id, 'post_tag' );
	if ( ! $terms || is_wp_error( $terms ) ) {
		return $out;
	}
	foreach ( $terms as $t ) {
		if ( get_term_meta( $t->term_id, 'qs_kind', true ) === $kind ) {
			$out[] = $t;
		}
	}
	return $out;
}

function qs_eh_hub_id( $term ) {
	$id = (int) get_term_meta( $term->term_id, 'qs_hub', true );
	return ( $id && 'publish' === get_post_status( $id ) ) ? $id : 0;
}

function qs_eh_stage( $p ) {
	$t = wp_strip_all_tags( html_entity_decode( get_the_title( $p ), ENT_QUOTES, 'UTF-8' ) );
	if ( has_category( 8, $p ) ) {
		$year = preg_match( '/\b(20\d\d)\b/', $t, $y ) ? $y[1] : get_the_date( 'Y', $p );
		return array( 'label' => 'Syllabus & Pattern', 'year' => $year );
	}
	$rules = array(
		'/final\s+(result|merit|select)|select(ion)?\s+list|select\s+panel/i' => 'Final Result',
		'/\bresults?\b|merit\s+list|shortlist/i'                       => 'Result',
		'/answer\s*key/i'                                                 => 'Answer Key',
		'/cut\s*-?\s*off/i'                                               => 'Cut Off',
		'/admit\s*card|hall\s*ticket|call\s*letter/i'                     => 'Admit Card',
		'/city\s+(intimation|slip)|exam\s+city/i'                         => 'Exam City',
		'/exam\s+date|exam\s+schedule|time\s*-?\s*table|schedule|postpon/i' => 'Exam Date',
		'/score\s*-?\s*card|marks/i'                                      => 'Score Card',
		'/notification|recruitment|vacanc|apply|bharti|application/i'     => 'Notification',
		'/syllabus|exam\s+pattern/i'                                      => 'Syllabus',
	);
	$stage = '';
	foreach ( $rules as $re => $label ) {
		if ( preg_match( $re, $t ) ) {
			$stage = $label;
			break;
		}
	}
	if ( '' === $stage ) {
		$stage = 'Update';
	}
	$q = '';
	if ( preg_match( '/\b(Tier|CBT|Paper|Phase)\s*-?\s*(III|II|I|\d)\b/i', $t, $m ) ) {
		$n = strtoupper( $m[2] );
		$n = strtr( $n, array( 'III' => '3', 'II' => '2', 'I' => '1' ) );
		$q = ucfirst( strtolower( $m[1] ) ) . '-' . $n;
		if ( 'Cbt' === ucfirst( strtolower( $m[1] ) ) ) {
			$q = 'CBT-' . $n;
		}
	} elseif ( preg_match( '/\b(Prelims|Mains|PET|PMT|PST|Interview|Skill Test|Typing|DV|Re-?Exam|Physical)\b/i', $t, $m ) ) {
		$q = ( strlen( $m[1] ) <= 3 ) ? strtoupper( $m[1] ) : ucwords( strtolower( $m[1] ) );
	}
	if ( $q && false === stripos( $stage, $q ) && 'Notification' !== $stage ) {
		$stage = $q . ' ' . $stage;
	}
	$year = preg_match( '/\b(20\d\d)\b/', $t, $y ) ? $y[1] : get_the_date( 'Y', $p );
	return array( 'label' => $stage, 'year' => $year );
}

function qs_eh_posts( $term_id, $limit = 100, $exclude = 0 ) {
	$args = array(
		'post_type'           => 'post',
		'post_status'         => 'publish',
		'posts_per_page'      => $limit,
		'tag_id'              => (int) $term_id,
		'orderby'             => 'modified',
		'order'               => 'DESC',
		'ignore_sticky_posts' => true,
		'no_found_rows'       => true,
	);
	if ( $exclude ) {
		$args['post__not_in'] = array( (int) $exclude );
	}
	$q = new WP_Query( $args );
	return $q->posts;
}

function qs_eh_short( $p, $exam ) {
	$t = wp_strip_all_tags( html_entity_decode( get_the_title( $p ), ENT_QUOTES, 'UTF-8' ) );
	$t = trim( preg_replace( '/^' . preg_quote( $exam, '/' ) . '\\s*/i', '', $t ) );
	$t = preg_split( '/[:,;|(]| - | – |\\s(?:for|For|FOR)\\s/u', $t )[0];
	$t = trim( preg_replace( '/\\b(OUT|Out|Released|Declared|Notification|Download|Link|Here|Now)\\b/u', '', $t ) );
	$t = trim( preg_replace( '/\\s+/', ' ', $t ) );
	if ( mb_strlen( $t ) > 38 ) {
		$t = rtrim( mb_substr( $t, 0, 36 ) ) . '…';
	}
	return '' !== $t ? $t : $exam;
}

function qs_eh_syllabus_post( $term_id ) {
	$q = new WP_Query( array(
		'post_type'           => 'post',
		'post_status'         => 'publish',
		'posts_per_page'      => 1,
		'tag_id'              => (int) $term_id,
		'cat'                 => 8,
		'orderby'             => 'date',
		'order'               => 'DESC',
		'ignore_sticky_posts' => true,
		'no_found_rows'       => true,
	) );
	return $q->posts ? $q->posts[0] : null;
}

/* ---------- Stage strip on posts ---------- */
add_filter( 'the_content', function ( $content ) {
	if ( ! is_singular( 'post' ) || ! in_the_loop() || ! is_main_query() ) {
		return $content;
	}
	$pid   = get_the_ID();
	$terms = qs_eh_terms( $pid, 'exam' );
	if ( ! $terms ) {
		return $content;
	}
	$term   = $terms[0];
	$hub    = qs_eh_hub_id( $term );
	$others = qs_eh_posts( $term->term_id, 7, $pid );
	if ( ! $others && ! $hub ) {
		return $content;
	}
	$items = array_merge( array( get_post( $pid ) ), $others );
	$syl   = qs_eh_syllabus_post( $term->term_id );
	if ( $syl && ! in_array( (int) $syl->ID, array_map( function ( $x ) { return (int) $x->ID; }, $items ), true ) ) {
		$items[] = $syl;
	}
	usort( $items, function ( $a, $b ) { return strcmp( $b->post_modified, $a->post_modified ); } );

	$h  = '<div class="qs-eh-strip"><div class="qs-eh-head"><span class="qs-eh-title">' . esc_html( $term->name ) . ': All Updates</span>';
	if ( $hub ) {
		$h .= '<a class="qs-eh-all" href="' . esc_url( get_permalink( $hub ) ) . '">View All &rarr;</a>';
	}
	$h .= '</div><div class="qs-eh-chips">';
	$lab = array();
	$cnt = array();
	foreach ( $items as $p ) {
		$s                = qs_eh_stage( $p );
		$lab[ $p->ID ]    = $s['label'] . ' ' . $s['year'];
		$cnt[ $lab[ $p->ID ] ] = ( $cnt[ $lab[ $p->ID ] ] ?? 0 ) + 1;
	}
	foreach ( $items as $p ) {
		$l = $lab[ $p->ID ];
		if ( $cnt[ $l ] > 1 ) {
			$l = qs_eh_short( $p, $term->name );
		}
		$txt = esc_html( $l );
		if ( (int) $p->ID === (int) $pid ) {
			$h .= '<span class="qs-eh-chip is-cur">' . $txt . '</span>';
		} else {
			$h .= '<a class="qs-eh-chip" href="' . esc_url( get_permalink( $p ) ) . '" title="' . esc_attr( wp_strip_all_tags( get_the_title( $p ) ) ) . '">' . $txt . '</a>';
		}
	}
	$h .= '</div></div>';

	$pos = strpos( $content, '</p>' );
	if ( false !== $pos && $pos < 4000 ) {
		return substr( $content, 0, $pos + 4 ) . $h . substr( $content, $pos + 4 );
	}
	return $h . $content;
}, 6 );

/* ---------- Shortcodes ---------- */
function qs_eh_list_html( $posts, $show_year_groups = true ) {
	if ( ! $posts ) {
		return '<p class="qs-eh-empty">Updates will appear here as soon as they are released.</p>';
	}
	$groups = array();
	foreach ( $posts as $p ) {
		$s                       = qs_eh_stage( $p );
		$k                       = $show_year_groups ? $s['year'] : '_';
		$groups[ $k ][]          = array( $p, $s );
	}
	if ( $show_year_groups ) {
		krsort( $groups );
	}
	$h = '<div class="qs-eh-list">';
	foreach ( $groups as $year => $rows ) {
		if ( $show_year_groups ) {
			$h .= '<div class="qs-eh-year">' . esc_html( $year ) . '</div>';
		}
		foreach ( $rows as $r ) {
			list( $p, $s ) = $r;
			$h .= '<a class="qs-eh-row" href="' . esc_url( get_permalink( $p ) ) . '"><span class="qs-eh-pill">' . esc_html( $s['label'] ) . '</span><span class="qs-eh-rt">' . esc_html( wp_strip_all_tags( html_entity_decode( get_the_title( $p ), ENT_QUOTES, 'UTF-8' ) ) ) . '</span><span class="qs-eh-date">' . esc_html( get_the_modified_date( 'd M Y', $p ) ) . '</span></a>';
		}
	}
	return $h . '</div>';
}

add_shortcode( 'qs_exam_hub', function ( $atts ) {
	$a    = shortcode_atts( array( 'tag' => '', 'limit' => 100 ), $atts );
	$term = get_term_by( 'slug', sanitize_title( $a['tag'] ), 'post_tag' );
	if ( ! $term ) {
		return '';
	}
	$box = '';
	$syl = qs_eh_syllabus_post( $term->term_id );
	if ( $syl ) {
		$box = '<a class="qs-eh-syl" href="' . esc_url( get_permalink( $syl ) ) . '"><b>' . esc_html( $term->name ) . ' Selection Process, Exam Pattern &amp; Syllabus</b><span>' . esc_html( wp_strip_all_tags( html_entity_decode( get_the_title( $syl ), ENT_QUOTES, 'UTF-8' ) ) ) . ' &rarr;</span></a>';
	}
	return $box . qs_eh_list_html( qs_eh_posts( $term->term_id, (int) $a['limit'] ), true );
} );

add_shortcode( 'qs_board_hub', function ( $atts ) {
	$a     = shortcode_atts( array( 'board' => '', 'limit' => 300 ), $atts );
	$board = get_term_by( 'slug', sanitize_title( $a['board'] ), 'post_tag' );
	if ( ! $board ) {
		return '';
	}
	$group = (string) get_term_meta( $board->term_id, 'qs_board', true );
	$exams = get_terms( array(
		'taxonomy'   => 'post_tag',
		'hide_empty' => false,
		'meta_query' => array(
			array( 'key' => 'qs_kind', 'value' => 'exam' ),
			array( 'key' => 'qs_board', 'value' => $group ),
		),
		'orderby'    => 'name',
	) );
	$h = '';
	$cards = '';
	foreach ( (array) $exams as $t ) {
		$hub = qs_eh_hub_id( $t );
		if ( $hub ) {
			$cards .= '<a class="qs-eh-card" href="' . esc_url( get_permalink( $hub ) ) . '"><b>' . esc_html( $t->name ) . '</b><span>All updates &rarr;</span></a>';
		}
	}
	if ( $cards ) {
		$h .= '<div class="qs-eh-cards">' . $cards . '</div>';
	}
	$h .= '<h2 class="qs-eh-h">All ' . esc_html( preg_replace( '/\s*\(Board\)$/', '', $board->name ) ) . ' Updates</h2>';
	$h .= qs_eh_list_html( qs_eh_posts( $board->term_id, (int) $a['limit'] ), true );
	return $h;
} );

add_shortcode( 'qs_exams_index', function () {
	$terms = get_terms( array(
		'taxonomy'   => 'post_tag',
		'hide_empty' => false,
		'meta_query' => array( array( 'key' => 'qs_hub', 'value' => 0, 'compare' => '>', 'type' => 'NUMERIC' ) ),
		'orderby'    => 'name',
	) );
	$labels = qs_eh_group_labels();
	$boards = array();
	$exams  = array();
	foreach ( (array) $terms as $t ) {
		$hub = qs_eh_hub_id( $t );
		if ( ! $hub ) {
			continue;
		}
		$g = (string) get_term_meta( $t->term_id, 'qs_board', true );
		if ( 'board' === get_term_meta( $t->term_id, 'qs_kind', true ) ) {
			$boards[ $g ] = $hub;
		} else {
			$exams[ $g ][] = array( $t->name, $hub );
		}
	}
	$h = '<div class="qs-eh-index">';
	foreach ( $labels as $g => $label ) {
		if ( empty( $exams[ $g ] ) && empty( $boards[ $g ] ) ) {
			continue;
		}
		$h .= '<div class="qs-eh-grp"><div class="qs-eh-grp-h">' . esc_html( $label );
		if ( ! empty( $boards[ $g ] ) ) {
			$h .= ' <a href="' . esc_url( get_permalink( $boards[ $g ] ) ) . '">All ' . esc_html( $label ) . ' updates &rarr;</a>';
		}
		$h .= '</div><div class="qs-eh-cards">';
		foreach ( (array) ( $exams[ $g ] ?? array() ) as $e ) {
			$h .= '<a class="qs-eh-card" href="' . esc_url( get_permalink( $e[1] ) ) . '"><b>' . esc_html( $e[0] ) . '</b><span>All updates &rarr;</span></a>';
		}
		$h .= '</div></div>';
	}
	return $h . '</div>';
} );

/* ---------- Styles ---------- */
add_action( 'wp_head', function () {
	if ( is_admin() ) {
		return;
	}
	echo '<style id="qs-eh-css">'
		. '.qs-eh-strip{margin:12px 0 16px;padding:10px 12px;background:#FFF7F0;border:1px solid #FFD9BF;border-left:4px solid #F26B1D;border-radius:10px}'
		. '.qs-eh-head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:6px;margin-bottom:8px}'
		. '.qs-eh-title{font-weight:700;color:#052B51;font-size:14.5px}'
		. 'a.qs-eh-all{font-size:13px;font-weight:700;color:#F26B1D;text-decoration:none}'
		. '.qs-eh-chips{display:flex;flex-wrap:wrap;gap:6px}'
		. '.qs-eh-chip{display:inline-block;padding:4px 10px;border-radius:999px;font-size:12.5px;line-height:1.35;font-weight:600;background:#fff;border:1px solid #C9D5E3;color:#052B51!important;text-decoration:none!important}'
		. 'a.qs-eh-chip:hover{border-color:#F26B1D;color:#F26B1D!important}'
		. '.qs-eh-chip.is-cur{background:#052B51;border-color:#052B51;color:#fff!important}'
		. '.qs-eh-list{display:flex;flex-direction:column;gap:6px;margin:8px 0 18px}'
		. '.qs-eh-year{margin-top:8px;font-weight:800;color:#F26B1D;font-size:14px;border-bottom:2px solid #FFD9BF;padding-bottom:2px}'
		. 'a.qs-eh-row{display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px;padding:8px 10px;background:#fff;border:1px solid #E1E7EF;border-left:3px solid #052B51;border-radius:8px;text-decoration:none!important;color:#1F2937!important}'
		. 'a.qs-eh-row:hover{border-left-color:#F26B1D}'
		. '.qs-eh-pill{flex:0 0 auto;font-size:11.5px;font-weight:700;color:#fff;background:#052B51;border-radius:6px;padding:2px 7px}'
		. '.qs-eh-rt{flex:1 1 220px;font-size:14px;font-weight:600;line-height:1.4}'
		. 'a.qs-eh-row:hover .qs-eh-rt{color:#F26B1D}'
		. '.qs-eh-date{flex:0 0 auto;font-size:12px;color:#6B7280}'
		. '.qs-eh-cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:8px;margin:8px 0 16px}'
		. 'a.qs-eh-card{display:flex;flex-direction:column;gap:2px;padding:10px 12px;background:#fff;border:1px solid #E1E7EF;border-top:3px solid #F26B1D;border-radius:10px;text-decoration:none!important;color:#052B51!important}'
		. 'a.qs-eh-card b{font-size:14.5px}a.qs-eh-card span{font-size:12px;color:#F26B1D}'
		. '.qs-eh-grp{margin:0 0 6px}.qs-eh-grp-h{font-weight:800;color:#052B51;font-size:16px;margin-top:10px}.qs-eh-grp-h a{font-size:12.5px;font-weight:700;color:#F26B1D;text-decoration:none;margin-left:6px}'
		. '.page .qs-crumbs{font-size:12.5px;color:#6B7280;margin:0 0 6px}.page .qs-crumbs a{color:#052B51;text-decoration:none}.page .qs-crumbs .separator{margin:0 4px;color:#9CA3AF}'
		. 'a.qs-eh-syl{display:flex;flex-direction:column;gap:2px;margin:8px 0 12px;padding:10px 12px;background:#EEF4FF;border:1px solid #C7D7F5;border-left:4px solid #2563EB;border-radius:10px;text-decoration:none!important;color:#052B51!important}a.qs-eh-syl b{font-size:14.5px}a.qs-eh-syl span{font-size:13px;color:#2563EB}'
		. '.qs-eh-empty{color:#6B7280;font-style:italic}'
		. '.qs-eh-kv table{width:100%;border-collapse:collapse;margin:0}.qs-eh-kv td{border:1px solid #E1E7EF;padding:8px 10px;font-size:14.5px;vertical-align:top;line-height:1.45}.qs-eh-kv td:first-child{width:34%;font-weight:700;color:#052B51;background:#F5F8FC}'
		. '@media(max-width:700px){.qs-eh-pill{order:1}.qs-eh-date{order:2;margin-left:auto}.qs-eh-rt{order:3;flex-basis:100%}}'
		. '@media(max-width:600px){.qs-eh-chip{font-size:12px;padding:3px 8px}.qs-eh-rt{font-size:13.5px}.qs-eh-cards{grid-template-columns:repeat(2,minmax(0,1fr))}}'
		. '</style>';
}, 30 );

/* ---------- Breadcrumbs (Rank Math) ---------- */
function qs_eh_board_crumb( $group ) {
	$board = get_term_by( 'slug', $group . '-board', 'post_tag' );
	if ( $board && ( $bh = qs_eh_hub_id( $board ) ) ) {
		return array( trim( preg_replace( '/\s*\(Board\)$/', '', $board->name ) ), get_permalink( $bh ), 'hide_in_schema' => false );
	}
	return null;
}
add_filter( 'rank_math/frontend/breadcrumb/items', function ( $crumbs ) {
	if ( count( $crumbs ) < 2 ) {
		return $crumbs;
	}
	$mid = array();
	if ( is_singular( 'post' ) ) {
		$pid  = get_queried_object_id();
		$exam = qs_eh_terms( $pid, 'exam' );
		if ( $exam && ( $hub = qs_eh_hub_id( $exam[0] ) ) ) {
			$bc = qs_eh_board_crumb( (string) get_term_meta( $exam[0]->term_id, 'qs_board', true ) );
			if ( $bc ) {
				$mid[] = $bc;
			}
			$mid[] = array( $exam[0]->name, get_permalink( $hub ), 'hide_in_schema' => false );
		} else {
			$board = qs_eh_terms( $pid, 'board' );
			if ( $board ) {
				$bc = qs_eh_board_crumb( (string) get_term_meta( $board[0]->term_id, 'qs_board', true ) );
				if ( $bc ) {
					$mid[] = $bc;
				}
			}
		}
	} elseif ( is_page() ) {
		$slug = (string) get_post_meta( get_queried_object_id(), 'qs_hub_term', true );
		$term = $slug ? get_term_by( 'slug', $slug, 'post_tag' ) : null;
		if ( $term && 'exam' === get_term_meta( $term->term_id, 'qs_kind', true ) ) {
			$bc = qs_eh_board_crumb( (string) get_term_meta( $term->term_id, 'qs_board', true ) );
			if ( $bc ) {
				$mid[] = $bc;
			}
		}
	}
	if ( ! $mid ) {
		return $crumbs;
	}
	$last = array_pop( $crumbs );
	return array_merge( array( $crumbs[0] ), $mid, array( $last ) );
} );

/* ---------- Tag archives: redirect to hub or noindex; hide tags in post footer ---------- */
add_action( 'template_redirect', function () {
	if ( ! is_tag() ) {
		return;
	}
	$t   = get_queried_object();
	$hub = ( $t && isset( $t->term_id ) ) ? qs_eh_hub_id( $t ) : 0;
	if ( $hub ) {
		wp_safe_redirect( get_permalink( $hub ), 301 );
		exit;
	}
} );
add_filter( 'rank_math/frontend/robots', function ( $robots ) {
	if ( is_tag() ) {
		$robots['index']  = 'noindex';
		$robots['follow'] = 'follow';
	}
	return $robots;
} );
add_filter( 'generate_footer_entry_meta_items', function ( $items ) {
	return array_values( array_diff( (array) $items, array( 'tags' ) ) );
} );
add_filter( 'generate_show_tags', '__return_false' );

/* ---------- Admin REST: tag without touching modified date ---------- */
add_action( 'rest_api_init', function () {
	register_rest_route( 'qs/v1', '/exam-tag', array(
		'methods'             => 'POST',
		'permission_callback' => function () { return current_user_can( 'edit_others_posts' ); },
		'callback'            => function ( WP_REST_Request $r ) {
			$ids    = array_map( 'intval', (array) $r->get_param( 'ids' ) );
			$add    = array_map( 'intval', (array) $r->get_param( 'add' ) );
			$remove = array_map( 'intval', (array) $r->get_param( 'remove' ) );
			$out    = array();
			foreach ( $ids as $id ) {
				if ( 'post' !== get_post_type( $id ) ) {
					continue;
				}
				if ( $add ) {
					wp_set_post_terms( $id, $add, 'post_tag', true );
				}
				if ( $remove ) {
					wp_remove_object_terms( $id, $remove, 'post_tag' );
				}
				$out[ $id ] = wp_get_post_terms( $id, 'post_tag', array( 'fields' => 'slugs' ) );
			}
			return $out;
		},
	) );
} );

/* ---------- Cache: purge siblings + hubs when a tagged post changes ---------- */
function qs_eh_purge_for( $post_id ) {
	if ( ! class_exists( 'QS_Cache' ) || 'post' !== get_post_type( $post_id ) ) {
		return;
	}
	$tokens = array();
	foreach ( array( 'exam', 'board' ) as $kind ) {
		foreach ( qs_eh_terms( $post_id, $kind ) as $t ) {
			$hub = qs_eh_hub_id( $t );
			if ( $hub ) {
				$tokens[] = 'qs_p' . $hub;
			}
			if ( 'exam' === $kind ) {
				foreach ( qs_eh_posts( $t->term_id, 30, $post_id ) as $p ) {
					$tokens[] = 'qs_p' . $p->ID;
				}
				$g     = (string) get_term_meta( $t->term_id, 'qs_board', true );
				$board = get_term_by( 'slug', $g . '-board', 'post_tag' );
				if ( $board && ( $bh = qs_eh_hub_id( $board ) ) ) {
					$tokens[] = 'qs_p' . $bh;
				}
			}
		}
	}
	if ( $tokens ) {
		$idx = get_page_by_path( 'exams' );
		if ( $idx ) {
			$tokens[] = 'qs_p' . $idx->ID;
		}
		QS_Cache::purge( array_values( array_unique( $tokens ) ), 'Exam hub siblings' );
	}
}
add_action( 'wp_after_insert_post', function ( $post_id, $post ) {
	if ( $post && 'post' === $post->post_type && 'publish' === $post->post_status ) {
		qs_eh_purge_for( $post_id );
	}
}, 20, 2 );
add_action( 'set_object_terms', function ( $object_id, $terms, $tt_ids, $taxonomy ) {
	if ( 'post_tag' === $taxonomy && 'publish' === get_post_status( $object_id ) ) {
		qs_eh_purge_for( $object_id );
	}
}, 20, 4 );

/* ---------- Breadcrumbs on hub pages (own HTML; GP pages use generate_before_page_title) ---------- */
add_action( 'generate_before_page_title', function () {
	if ( ! is_page() ) {
		return;
	}
	$id   = get_queried_object_id();
	$slug = (string) get_post_meta( $id, 'qs_hub_term', true );
	if ( ! $slug && ! is_page( 'exams' ) ) {
		return;
	}
	$parts = array( '<a href="' . esc_url( home_url( '/' ) ) . '">Home</a>' );
	$parts[] = '<a href="' . esc_url( home_url( '/exams/' ) ) . '">Exams</a>';
	$term = $slug ? get_term_by( 'slug', $slug, 'post_tag' ) : null;
	if ( $term && 'exam' === get_term_meta( $term->term_id, 'qs_kind', true ) ) {
		$bc = qs_eh_board_crumb( (string) get_term_meta( $term->term_id, 'qs_board', true ) );
		if ( $bc ) {
			$parts[] = '<a href="' . esc_url( $bc[1] ) . '">' . esc_html( $bc[0] ) . '</a>';
		}
		$parts[] = '<span>' . esc_html( $term->name ) . '</span>';
	} elseif ( $term ) {
		$parts[] = '<span>' . esc_html( trim( preg_replace( '/\s*\(Board\)$/', '', $term->name ) ) ) . '</span>';
	} else {
		array_pop( $parts );
		$parts[] = '<span>All Exams</span>';
	}
	echo '<div class="qs-crumbs"><nav aria-label="breadcrumbs">' . implode( '<span class="separator">&rsaquo;</span>', $parts ) . '</nav></div>';
} );
