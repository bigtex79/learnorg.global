<?php
/**
 * ILO theme functions.
 *
 * @package ilo
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'ILO_VERSION', '1.1.4' );

/* ---------- Setup ---------- */
add_action( 'after_setup_theme', function () {
	add_theme_support( 'editor-styles' );
	add_theme_support( 'post-thumbnails' );
	add_theme_support( 'responsive-embeds' );
	add_editor_style( array( 'assets/css/ilo.css', 'assets/css/backgrounds.css', 'assets/css/wp.css' ) );
} );

/* ---------- Styles and script ---------- */
add_action( 'wp_enqueue_scripts', function () {
	$uri = get_theme_file_uri( 'assets/' );
	wp_enqueue_style( 'ilo', $uri . 'css/ilo.css', array(), ILO_VERSION );
	wp_enqueue_style( 'ilo-backgrounds', $uri . 'css/backgrounds.css', array( 'ilo' ), ILO_VERSION );
	wp_enqueue_style( 'ilo-wp', $uri . 'css/wp.css', array( 'ilo' ), ILO_VERSION );
	wp_enqueue_script( 'ilo', $uri . 'js/ilo.js', array(), ILO_VERSION, array( 'strategy' => 'defer', 'in_footer' => true ) );
} );

/* ---------- Language helpers ---------- */
function ilo_is_norwegian() {
	if ( is_page() ) {
		return 'page-no' === get_page_template_slug( get_queried_object_id() );
	}
	return false;
}

add_filter( 'language_attributes', function ( $output ) {
	if ( ilo_is_norwegian() ) {
		$output = preg_replace( '/lang="[^"]*"/', 'lang="nb-NO"', $output );
	}
	return $output;
} );

function ilo_current_path() {
	$path = wp_parse_url( isset( $_SERVER['REQUEST_URI'] ) ? wp_unslash( $_SERVER['REQUEST_URI'] ) : '/', PHP_URL_PATH ); // phpcs:ignore
	$home = wp_parse_url( home_url( '/' ), PHP_URL_PATH );
	if ( $home && '/' !== $home && 0 === strpos( $path, $home ) ) {
		$path = '/' . substr( $path, strlen( $home ) );
	}
	return '/' . trim( (string) $path, '/' ) . '/';
}

/** Pages whose other-language copy lives at a different address. */
function ilo_language_pairs() {
	return array(
		'/book-resources/systems-thinking-with-obeya/' => '/book-resources/systemtenkning-med-obeya/',
	);
}

function ilo_counterpart( $lang ) {
	$path  = ilo_current_path();
	$pairs = ilo_language_pairs();
	if ( 'no' === $lang ) {
		$flip = array_flip( $pairs );
		if ( isset( $flip[ $path ] ) ) {
			return $flip[ $path ];
		}
		if ( 0 === strpos( $path, '/no/' ) ) {
			$en = substr( $path, 3 );
			return ( '/' === $en || get_page_by_path( trim( $en, '/' ) ) ) ? $en : '/';
		}
		return '/';
	}
	if ( isset( $pairs[ $path ] ) ) {
		return $pairs[ $path ];
	}
	$no = '/' === $path ? '/no/' : '/no' . $path;
	return get_page_by_path( trim( $no, '/' ) ) ? $no : '/no/';
}

/* ---------- Shortcodes used in the header and footer ---------- */
function ilo_icon( $name ) {
	$paths = array(
		'pin'   => 'M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z',
		'mail'  => 'M3 5h18a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1zm9 7.2L4.4 7H4v.6l8 5.5 8-5.5V7h-.4L12 12.2z',
		'phone' => 'M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.6a1 1 0 0 1-.25 1l-2.2 2.2z',
	);
	return '<svg viewBox="0 0 24 24" width="14" height="14" fill="#078586" aria-hidden="true"><path d="' . $paths[ $name ] . '"/></svg>';
}

add_shortcode( 'ilo_topbar', function ( $atts ) {
	$no = 'no' === shortcode_atts( array( 'lang' => 'en' ), $atts )['lang'];
	return '<div class="topbar"><div class="container"><div class="group">'
		. '<span class="item hide-sm">' . ilo_icon( 'pin' ) . '<b>' . ( $no ? 'Sted' : 'Location' ) . '</b> ' . ( $no ? 'Skien' : 'Skien, Norway' ) . '</span>'
		. '<span class="item">' . ilo_icon( 'mail' ) . '<b>' . ( $no ? 'E-post' : 'Email' ) . '</b> <a href="mailto:gabi@learnorg.global">gabi@learnorg.global</a></span>'
		. '</div><div class="group">'
		. '<span class="item">' . ilo_icon( 'phone' ) . '<b>' . ( $no ? 'Telefon' : 'Phone' ) . '</b> <a href="tel:+4748287000">+47 48 28 70 00</a></span>'
		. '</div></div></div>';
} );

add_shortcode( 'ilo_brand', function ( $atts ) {
	$no = 'no' === shortcode_atts( array( 'lang' => 'en' ), $atts )['lang'];
	return '<a class="brand" href="' . esc_url( home_url( $no ? '/no/' : '/' ) ) . '">'
		. '<img class="brand-mark-img" src="' . esc_url( get_theme_file_uri( 'assets/img/ilo-mark.png' ) ) . '" alt="ILO" width="136" height="44">'
		. '<span class="brand-name">Institute for Learning<br>Organizations</span></a>';
} );

add_shortcode( 'ilo_lang_switch', function ( $atts ) {
	$no    = 'no' === shortcode_atts( array( 'lang' => 'en' ), $atts )['lang'];
	$other = esc_url( home_url( ilo_counterpart( $no ? 'no' : 'en' ) ) );
	if ( $no ) {
		return '<div class="lang-switch" role="navigation" aria-label="Language / Språk"><a href="' . $other . '" hreflang="en" lang="en" title="English">EN</a><a aria-current="true" lang="nb">NO</a></div>';
	}
	return '<div class="lang-switch" role="navigation" aria-label="Language / Språk"><a aria-current="true" lang="en">EN</a><a href="' . $other . '" hreflang="nb" lang="nb" title="Norsk">NO</a></div>';
} );

add_shortcode( 'ilo_footer_logo', function () {
	return '<img class="footer-logo" src="' . esc_url( get_theme_file_uri( 'assets/img/ilo-mark-light.png' ) ) . '" alt="ILO">';
} );

add_shortcode( 'ilo_year', function () {
	return esc_html( wp_date( 'Y' ) );
} );

/* Shortcodes in the header/footer template parts */
add_filter( 'render_block_core/template-part', 'do_shortcode', 20 );

/* ---------- Head: favicon, description ---------- */
add_action( 'wp_head', function () {
	if ( ! has_site_icon() ) {
		echo '<link rel="icon" href="' . esc_url( get_theme_file_uri( 'assets/img/favicon.png' ) ) . '">' . "\n";
	}
	$seo_plugin = defined( 'WPSEO_VERSION' ) || class_exists( 'RankMath' ) || defined( 'AIOSEO_VERSION' );
	if ( ! $seo_plugin && is_page() ) {
		$desc = get_post_meta( get_queried_object_id(), '_ilo_description', true );
		if ( $desc ) {
			echo '<meta name="description" content="' . esc_attr( $desc ) . '">' . "\n";
		}
	}
}, 2 );

/* ---------- Old addresses from the previous site ---------- */
function ilo_redirects() {
	return array(
		'/about-us/'                            => '/about/',
		'/blank/'                               => '/events/trippel-l/',
		'/trippel-l/'                           => '/events/trippel-l/',
		'/book-resources/'                      => '/resources/#books',
		'/courses/'                             => '/events/',
		'/det-er-ledelse/'                      => '/book-resources/det-er-ledelse/',
		'/e-learning/'                          => '/events/#online',
		'/e-learning-1/'                        => '/events/#online',
		'/e-learning-services/'                 => '/events/#online',
		'/estore/'                              => '/events/#online',
		'/upcoming-webinars/'                   => '/events/#online',
		'/workshops-and-webinars/'              => '/events/#online',
		'/e-resources/'                         => '/resources/',
		'/items/'                               => '/resources/',
		'/general-5/'                           => '/book-resources/systems-thinking-with-obeya/',
		'/laerende-organisasjoner/'             => '/book-resources/laerende-organisasjoner/',
		'/lean-ledelse-for-laerende-organisas/' => '/book-resources/lean-ledelse/',
		'/obeya-dagseminar/'                    => '/events/obeya-day-seminar/',
		'/off-site-training/'                   => '/training/#off-site',
		'/open-resources/'                      => '/resources/#library',
		'/past-events/'                         => '/events/#past',
		'/sensei-mentorship-1/'                 => '/sensei-mentorship/',
		'/no/e-learning/'                       => '/no/events/#online',
	);
}

add_action( 'template_redirect', function () {
	$map  = ilo_redirects();
	$path = ilo_current_path();
	if ( isset( $map[ $path ] ) ) {
		wp_safe_redirect( home_url( $map[ $path ] ), 301 );
		exit;
	}
}, 1 );

/* ---------- After the page import: use "Home" as the front page ---------- */
add_action( 'admin_init', function () {
	if ( get_option( 'ilo_front_page_set' ) ) {
		return;
	}
	$home = get_page_by_path( 'home' );
	if ( $home && 'publish' === $home->post_status ) {
		update_option( 'show_on_front', 'page' );
		update_option( 'page_on_front', $home->ID );
		update_option( 'ilo_front_page_set', 1 );
		flush_rewrite_rules( false );
	}
} );

/* Pretty addresses (/services/) are needed for the menu links */
add_action( 'after_switch_theme', function () {
	if ( '' === get_option( 'permalink_structure' ) ) {
		update_option( 'permalink_structure', '/%postname%/' );
		flush_rewrite_rules( false );
	}
} );

/* ---------- One-time repair of picture addresses from the first import ----------
 * Import files before theme 1.0.1 had no <guid> on attachments, and the importer then
 * glued an upload address into every picture link, e.g.
 *   https://site/wp-content/uploads/2026/12/senge.jpgwp-content/uploads/2026/12/book-obeya.jpg
 * This turns those back into https://site/wp-content/uploads/2026/12/book-obeya.jpg.
 */
function ilo_repair_picture_addresses() {
	global $wpdb;
	$pattern = '#/wp-content/uploads/[0-9]{4}/[0-9]{2}/[^"\'\s/<>]+?\.(?:jpe?g|png|gif|webp|avif|svg|pdf|docx?|pptx?|xlsx?)(?=wp-content/)#i';
	$ids     = $wpdb->get_col( "SELECT ID FROM {$wpdb->posts} WHERE post_content REGEXP '\\.(jpe?g|png|gif|webp|avif|svg|pdf|docx?|pptx?|xlsx?)wp-content/'" );
	$fixed   = 0;
	foreach ( $ids as $id ) {
		$content = get_post_field( 'post_content', $id, 'raw' );
		$new     = preg_replace( $pattern, '/', $content );
		if ( $new && $new !== $content ) {
			$wpdb->update( $wpdb->posts, array( 'post_content' => $new ), array( 'ID' => $id ) );
			clean_post_cache( $id );
			$fixed++;
		}
	}
	return $fixed;
}

add_action( 'admin_init', function () {
	if ( get_option( 'ilo_picture_repair_101' ) ) {
		return;
	}
	$fixed = ilo_repair_picture_addresses();
	update_option( 'ilo_picture_repair_101', $fixed ? $fixed : 'none' );
	if ( $fixed ) {
		set_transient( 'ilo_picture_repair_notice', $fixed, 300 );
	}
} );

add_action( 'admin_notices', function () {
	$fixed = get_transient( 'ilo_picture_repair_notice' );
	if ( $fixed ) {
		delete_transient( 'ilo_picture_repair_notice' );
		echo '<div class="notice notice-success is-dismissible"><p>' . esc_html( sprintf( 'ILO theme: picture addresses repaired on %d pages.', (int) $fixed ) ) . '</p></div>';
	}
} );

/* ---------- One-time switch to American spelling (theme 1.0.2) ----------
 * organisation -> organization (also organise, organised, organising...), keeping capitals.
 * Changes visible text and alt/title/aria-label only; links, file names and block settings stay as they are.
 * Covers pages, posts, and any header/footer/navigation saved from the Site Editor.
 */
function ilo_us_text( $text ) {
	return preg_replace_callback(
		'/\b(organi)(s)(ations?|ational(?:ly)?|e[sdr]?|ers|ing)\b/i',
		function ( $m ) {
			return $m[1] . ( 'S' === $m[2] ? 'Z' : 'z' ) . $m[3];
		},
		(string) $text
	);
}

function ilo_us_html( $html ) {
	$parts = preg_split( '/(<!--.*?-->|<[^>]+>)/s', (string) $html, -1, PREG_SPLIT_DELIM_CAPTURE );
	foreach ( $parts as $i => $part ) {
		if ( 0 === strpos( $part, '<!--' ) ) {
			continue;
		}
		if ( 0 === strpos( $part, '<' ) ) {
			$parts[ $i ] = preg_replace_callback(
				'/\b(alt|title|aria-label)="([^"]*)"/i',
				function ( $m ) {
					return $m[1] . '="' . ilo_us_text( $m[2] ) . '"';
				},
				$part
			);
		} else {
			$parts[ $i ] = ilo_us_text( $part );
		}
	}
	return implode( '', $parts );
}

function ilo_switch_to_us_spelling() {
	global $wpdb;
	$rows  = $wpdb->get_results( "SELECT ID, post_title, post_content, post_excerpt FROM {$wpdb->posts} WHERE post_type <> 'revision' AND ( post_title LIKE '%organis%' OR post_content LIKE '%organis%' OR post_excerpt LIKE '%organis%' )" );
	$fixed = 0;
	foreach ( $rows as $r ) {
		$new = array(
			'post_title'   => ilo_us_text( $r->post_title ),
			'post_content' => ilo_us_html( $r->post_content ),
			'post_excerpt' => ilo_us_text( $r->post_excerpt ),
		);
		if ( $new['post_title'] !== $r->post_title || $new['post_content'] !== $r->post_content || $new['post_excerpt'] !== $r->post_excerpt ) {
			$wpdb->update( $wpdb->posts, $new, array( 'ID' => $r->ID ) );
			clean_post_cache( $r->ID );
			$fixed++;
		}
	}
	foreach ( array( '_ilo_description', '_wp_attachment_image_alt' ) as $key ) {
		$metas = $wpdb->get_results( $wpdb->prepare( "SELECT meta_id, post_id, meta_value FROM {$wpdb->postmeta} WHERE meta_key = %s AND meta_value LIKE %s", $key, '%organis%' ) );
		foreach ( $metas as $m ) {
			$wpdb->update( $wpdb->postmeta, array( 'meta_value' => ilo_us_text( $m->meta_value ) ), array( 'meta_id' => $m->meta_id ) );
			clean_post_cache( $m->post_id );
		}
	}
	foreach ( array( 'blogname', 'blogdescription' ) as $opt ) {
		$v = get_option( $opt );
		if ( is_string( $v ) && ilo_us_text( $v ) !== $v ) {
			update_option( $opt, ilo_us_text( $v ) );
		}
	}
	return $fixed;
}

add_action( 'admin_init', function () {
	if ( get_option( 'ilo_us_spelling_102' ) ) {
		return;
	}
	$fixed = ilo_switch_to_us_spelling();
	update_option( 'ilo_us_spelling_102', $fixed ? $fixed : 'none' );
	set_transient( 'ilo_us_spelling_notice', $fixed, 300 );
} );

add_action( 'admin_notices', function () {
	$fixed = get_transient( 'ilo_us_spelling_notice' );
	if ( false !== $fixed ) {
		delete_transient( 'ilo_us_spelling_notice' );
		echo '<div class="notice notice-success is-dismissible"><p>' . esc_html( sprintf( 'ILO theme: "Organisations" changed to "Organizations" on %d pages.', (int) $fixed ) ) . '</p></div>';
	}
} );

/* ---------- Content updates shipped with the theme ----------
 * assets/content/update-<version>.json holds pages to create or replace (built by tools/make_content_update.py).
 * Each file is applied once, the first time the dashboard is opened after the theme is uploaded.
 * Pictures are pointed at the copies already in the Media Library.
 */
function ilo_local_picture_urls( $content ) {
	return preg_replace_callback(
		'#https://bigtex79\.github\.io/learnorg\.global/preview/site/assets/img/([^"\'\s)?]+)#',
		function ( $m ) {
			global $wpdb;
			$name = basename( $m[1] );
			$id   = $wpdb->get_var( $wpdb->prepare( "SELECT post_id FROM {$wpdb->postmeta} WHERE meta_key = '_wp_attached_file' AND ( meta_value = %s OR meta_value LIKE %s ) ORDER BY post_id DESC LIMIT 1", $name, '%/' . $wpdb->esc_like( $name ) ) );
			if ( $id && ( $url = wp_get_attachment_url( $id ) ) ) {
				return $url;
			}
			if ( file_exists( get_theme_file_path( 'assets/img/' . $name ) ) ) {
				return get_theme_file_uri( 'assets/img/' . $name );
			}
			return $m[0];
		},
		$content
	);
}

function ilo_apply_content_update( $file ) {
	global $wpdb;
	$data = json_decode( file_get_contents( $file ), true );
	if ( empty( $data['pages'] ) ) {
		return array( 0, 0 );
	}
	$created = 0;
	$updated = 0;
	kses_remove_filters();
	foreach ( $data['pages'] as $p ) {
		$path    = trim( $p['path'], '/' );
		$content = ilo_local_picture_urls( $p['content'] );
		$page    = get_page_by_path( $path, OBJECT, 'page' );
		if ( $page ) {
			$wpdb->update( $wpdb->posts, array( 'post_title' => $p['title'], 'post_content' => $content ), array( 'ID' => $page->ID ) );
			clean_post_cache( $page->ID );
			$id = $page->ID;
			$updated++;
		} else {
			$parent = 0;
			if ( false !== strpos( $path, '/' ) ) {
				$pp = get_page_by_path( dirname( $path ), OBJECT, 'page' );
				if ( ! $pp ) {
					continue;
				}
				$parent = $pp->ID;
			}
			$id = wp_insert_post(
				array(
					'post_type'    => 'page',
					'post_status'  => 'publish',
					'post_title'   => $p['title'],
					'post_name'    => basename( $path ),
					'post_parent'  => $parent,
					'post_content' => $content,
				)
			);
			if ( ! $id || is_wp_error( $id ) ) {
				continue;
			}
			$wpdb->update( $wpdb->posts, array( 'post_content' => $content ), array( 'ID' => $id ) );
			clean_post_cache( $id );
			$created++;
		}
		if ( 'nb' === $p['lang'] ) {
			update_post_meta( $id, '_wp_page_template', 'page-no' );
		}
		if ( ! empty( $p['desc'] ) ) {
			update_post_meta( $id, '_ilo_description', $p['desc'] );
		}
	}
	kses_init_filters();
	return array( $created, $updated );
}

add_action( 'admin_init', function () {
	$done = (array) get_option( 'ilo_content_updates', array() );
	foreach ( glob( get_theme_file_path( 'assets/content/update-*.json' ) ) as $file ) {
		$key = basename( $file, '.json' );
		if ( in_array( $key, $done, true ) ) {
			continue;
		}
		list( $created, $updated ) = ilo_apply_content_update( $file );
		$done[] = $key;
		update_option( 'ilo_content_updates', $done );
		set_transient( 'ilo_content_update_notice', array( $created, $updated ), 300 );
	}
}, 20 );

add_action( 'admin_notices', function () {
	$n = get_transient( 'ilo_content_update_notice' );
	if ( $n ) {
		delete_transient( 'ilo_content_update_notice' );
		echo '<div class="notice notice-success is-dismissible"><p>' . esc_html( sprintf( 'ILO theme: %d new pages added and %d pages updated with the client\'s changes.', (int) $n[0], (int) $n[1] ) ) . '</p></div>';
	}
} );
