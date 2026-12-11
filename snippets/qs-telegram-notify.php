/**
 * QuickSarkari – Telegram Notify
 * Sends a ready share-message to the site owner's Telegram chat.
 * Called only by logged-in editors/admins (REST: POST /wp-json/qs/v1/tg-notify with {"text": "..."}).
 */

// Paste the QuickTracker bot token and your chat ID (both shown in QuickTracker Settings) between the quotes.
define( 'QS_TG_BOT_TOKEN', 'PASTE_BOT_TOKEN_HERE' );
define( 'QS_TG_CHAT_ID', 'PASTE_CHAT_ID_HERE' );

add_action( 'rest_api_init', function () {
	register_rest_route( 'qs/v1', '/tg-notify', array(
		'methods'             => 'POST',
		'permission_callback' => function () { return current_user_can( 'edit_posts' ); },
		'callback'            => 'qs_tg_notify_send',
	) );
} );

function qs_tg_api( $method, $args = array() ) {
	$res = wp_remote_post( 'https://api.telegram.org/bot' . QS_TG_BOT_TOKEN . '/' . $method, array(
		'timeout' => 20,
		'body'    => $args,
	) );
	if ( is_wp_error( $res ) ) {
		return array( 'ok' => false, 'description' => $res->get_error_message() );
	}
	return json_decode( wp_remote_retrieve_body( $res ), true );
}

function qs_tg_notify_send( WP_REST_Request $req ) {
	$text = trim( (string) $req->get_param( 'text' ) );
	if ( $text === '' ) {
		return new WP_Error( 'qs_tg_empty', 'Message text is empty.', array( 'status' => 400 ) );
	}
	$chat = QS_TG_CHAT_ID;
	$out = qs_tg_api( 'sendMessage', array(
		'chat_id'                  => $chat,
		'text'                     => $text,
		'disable_web_page_preview' => 'false',
	) );
	return array( 'ok' => ! empty( $out['ok'] ), 'telegram' => isset( $out['description'] ) ? $out['description'] : 'sent' );
}
