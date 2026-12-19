<?php
/*
Plugin Name: XCL Privacy
Description: Keeps account names private: hides the user list from the public REST API and sitemaps, sends author pages to the home page, and sets the admin account's public web name to xcl-dev.
Version: 1.0.0
Author: XCL Dev
*/
if (!defined('ABSPATH')) exit;

// Public REST API: no user list for visitors who aren't logged in.
add_filter('rest_endpoints', function ($endpoints) {
    if (is_user_logged_in()) return $endpoints;
    foreach (array_keys($endpoints) as $route) {
        if (strpos($route, '/wp/v2/users') === 0) unset($endpoints[$route]);
    }
    return $endpoints;
});

// No user sitemap.
add_filter('wp_sitemaps_add_provider', function ($provider, $name) {
    return $name === 'users' ? false : $provider;
}, 10, 2);

// Author pages and ?author=N lookups go to the home page.
add_action('template_redirect', function () {
    if (!is_user_logged_in() && (is_author() || isset($_GET['author']))) {
        wp_safe_redirect(home_url('/'), 301);
        exit;
    }
});
add_filter('author_link', function () { return home_url('/'); });

// One time: give accounts whose web name is a personal name the public web name "xcl-dev".
add_action('admin_init', function () {
    if (get_option('xcl_privacy_slug_v1') || !current_user_can('edit_users')) return;
    foreach (get_users(['role' => 'administrator']) as $u) {
        if ($u->user_nicename !== 'admin' && $u->user_nicename !== 'xcl-dev') {
            wp_update_user(['ID' => $u->ID, 'user_nicename' => 'xcl-dev']);
            break;
        }
    }
    update_option('xcl_privacy_slug_v1', 1);
});
