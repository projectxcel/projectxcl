<?php
/*
 * Plugin Name: XCL Home Page
 * Description: The projectxcl.com homepage design (mining, faucet, tip bot, Pay with XCL, transparency, ChaosSnail bridge). Kept in a plugin so theme updates can't remove it.
 * Version: 1.1.0
 * Author: Project Excelsior
 */
if (!defined('ABSPATH')) exit;

const XCL_HOME_TEMPLATE = 'page-xcl-chaos-snail.php';

add_filter('theme_page_templates', function ($templates) {
  $templates[XCL_HOME_TEMPLATE] = 'XCL Home (2026)';
  return $templates;
});

add_filter('template_include', function ($template) {
  if (is_page() && get_page_template_slug(get_queried_object_id()) === XCL_HOME_TEMPLATE) {
    return __DIR__ . '/home-template.php';
  }
  return $template;
}, 99);
