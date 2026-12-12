// 1) Latest Jobs (cat 3) is always the primary category when a post has it along with other categories.
add_action( 'set_object_terms', function ( $object_id, $terms, $tt_ids, $taxonomy ) {
	if ( 'category' !== $taxonomy || 'post' !== get_post_type( $object_id ) ) { return; }
	$cats = wp_get_post_categories( $object_id );
	if ( in_array( 3, $cats, true ) && count( $cats ) > 1 ) {
		update_post_meta( $object_id, 'rank_math_primary_category', 3 );
	} elseif ( (int) get_post_meta( $object_id, 'rank_math_primary_category', true ) === 3 && ! in_array( 3, $cats, true ) ) {
		delete_post_meta( $object_id, 'rank_math_primary_category' );
	}
}, 20, 4 );

// 2) Admin-only REST tool: set primary category and/or restore the modified date without touching anything else.
add_action( 'rest_api_init', function () {
	register_rest_route( 'qs/v1', '/post-tools', array(
		'methods'             => 'POST',
		'permission_callback' => function () { return current_user_can( 'manage_options' ); },
		'callback'            => function ( WP_REST_Request $r ) {
			global $wpdb;
			$id = (int) $r->get_param( 'id' );
			if ( ! $id || ! get_post( $id ) ) { return new WP_Error( 'qs_id', 'Bad post id', array( 'status' => 400 ) ); }
			$out = array( 'id' => $id );
			$pc = (int) $r->get_param( 'primary_cat' );
			if ( $pc ) { update_post_meta( $id, 'rank_math_primary_category', $pc ); $out['primary_cat'] = $pc; }
			$m = (string) $r->get_param( 'modified' ); // local time, Y-m-d H:i:s
			if ( $m && preg_match( '/^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d$/', $m ) ) {
				$wpdb->update( $wpdb->posts, array( 'post_modified' => $m, 'post_modified_gmt' => get_gmt_from_date( $m ) ), array( 'ID' => $id ) );
				clean_post_cache( $id );
				$out['modified'] = $m;
			}
			return $out;
		},
	) );
} );
