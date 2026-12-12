add_action( 'rest_api_init', function () {
	register_rest_route( 'qs/v1', '/fetch', array(
		'methods'             => 'POST',
		'permission_callback' => function () { return current_user_can( 'manage_options' ) && current_user_can( 'upload_files' ); },
		'callback'            => 'qs_fetch_to_media',
	) );
} );

function qs_fetch_to_media( WP_REST_Request $req ) {
	$url  = esc_url_raw( trim( (string) $req->get_param( 'url' ) ) );
	$name = sanitize_file_name( (string) $req->get_param( 'filename' ) );
	if ( ! $url || ! preg_match( '#^https?://#i', $url ) ) {
		return new WP_Error( 'qs_bad_url', 'Valid http(s) URL required', array( 'status' => 400 ) );
	}
	$args = array(
		'timeout'     => 90,
		'redirection' => 5,
		'user-agent'  => 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36',
		'headers'     => array( 'Accept' => 'application/pdf,image/*,*/*' ),
	);
	$res = wp_remote_get( $url, $args );
	if ( is_wp_error( $res ) ) { // many govt sites have broken SSL chains: retry once without verification
		$args['sslverify'] = false;
		$res = wp_remote_get( $url, $args );
	}
	if ( is_wp_error( $res ) ) {
		return new WP_Error( 'qs_fetch_failed', $res->get_error_message(), array( 'status' => 502 ) );
	}
	$code = wp_remote_retrieve_response_code( $res );
	$body = wp_remote_retrieve_body( $res );
	if ( 200 !== (int) $code || '' === $body ) {
		return new WP_Error( 'qs_fetch_http', 'Source returned HTTP ' . $code, array( 'status' => 502 ) );
	}
	$types = array(
		'pdf'  => array( "%PDF", 'application/pdf' ),
		'jpg'  => array( "\xFF\xD8\xFF", 'image/jpeg' ),
		'png'  => array( "\x89PNG", 'image/png' ),
		'webp' => array( 'RIFF', 'image/webp' ),
		'gif'  => array( 'GIF8', 'image/gif' ),
	);
	$ext = '';
	foreach ( $types as $e => $t ) {
		if ( 0 === strpos( $body, $t[0] ) && ( 'webp' !== $e || 'WEBP' === substr( $body, 8, 4 ) ) ) { $ext = $e; $mime = $t[1]; break; }
	}
	if ( ! $ext ) {
		return new WP_Error( 'qs_not_file', 'Not a PDF or image (site may be blocking the server). First bytes: ' . substr( preg_replace( '/[^\x20-\x7e]/', '.', $body ), 0, 80 ), array( 'status' => 415 ) );
	}
	if ( ! $name ) { $name = sanitize_file_name( basename( wp_parse_url( $url, PHP_URL_PATH ) ) ); }
	$name = preg_replace( '/\.[A-Za-z0-9]+$/', '', $name ) . '.' . $ext;
	$up = wp_upload_bits( $name, null, $body );
	if ( ! empty( $up['error'] ) ) {
		return new WP_Error( 'qs_upload', $up['error'], array( 'status' => 500 ) );
	}
	$id = wp_insert_attachment( array(
		'post_mime_type' => $mime,
		'post_title'     => preg_replace( '/\.[^.]+$/', '', str_replace( '_', ' ', basename( $up['file'] ) ) ),
		'post_status'    => 'inherit',
	), $up['file'] );
	if ( is_wp_error( $id ) ) { return $id; }
	if ( 0 === strpos( $mime, 'image/' ) ) {
		require_once ABSPATH . 'wp-admin/includes/image.php';
		wp_update_attachment_metadata( $id, wp_generate_attachment_metadata( $id, $up['file'] ) );
	}
	return array( 'id' => $id, 'source_url' => $up['url'], 'bytes' => strlen( $body ), 'mime' => $mime );
}
