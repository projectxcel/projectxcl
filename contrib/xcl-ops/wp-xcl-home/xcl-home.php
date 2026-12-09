<?php
/*
 * Plugin Name: XCL Home Page
 * Description: The projectxcl.com homepage and knowledge base in the XCL design (mining, faucet, tip bot, Pay with XCL, transparency, guides). Kept in a plugin so theme updates can't remove it.
 * Version: 1.2.3
 * Author: Project Excelsior
 */
if (!defined('ABSPATH')) exit;

const XCL_HOME_TEMPLATE = 'page-xcl-chaos-snail.php';
const XCL_GUIDE_TEMPLATE = 'page-xcl-guide.php';
// Older theme templates that no longer exist; render those pages with the guide layout.
const XCL_GUIDE_ALIASES = array('page-add-chaossnail-metamask.php', 'page-legal-disclaimer.php');

function xclg_sections() {
  return array(array('The basics', array('what-is-xcl', 'wallets', 'addresses-and-confirmations')), array('Get XCL', array('xcl-faucet', 'mining-pool', 'solo-mining', 'bounties')), array('Use XCL', array('tip-bot', 'pay-with-xcl', 'bridge', 'add-to-metamask', 'chaos-snail-name-service')), array('Stay safe', array('staying-safe')), array('Reference', array('network-facts', 'faq')));
}

function xclg_page($slug) {
  static $cache = array();
  if (!array_key_exists($slug, $cache)) {
    $q = get_posts(array('name' => $slug, 'post_type' => 'page', 'post_status' => 'publish', 'numberposts' => 1));
    $cache[$slug] = $q ? $q[0] : null;
  }
  return $cache[$slug];
}

function xclg_url($slug) {
  $p = xclg_page($slug);
  return $p ? get_permalink($p) : home_url('/');
}

function xclg_in_kb($slug) {
  if ($slug === 'learn') return true;
  foreach (xclg_sections() as $s) if (in_array($slug, $s[1], true)) return true;
  return false;
}

function xclg_order() {
  $o = array('start');
  foreach (xclg_sections() as $s) foreach ($s[1] as $slug) $o[] = $slug;
  return $o;
}

function xclg_prev_next($slug) {
  $o = array_values(array_filter(xclg_order(), function ($s) { return xclg_page($s) !== null; }));
  $i = array_search($slug, $o, true);
  if ($i === false) return array(null, null);
  $mk = function ($s) { $p = xclg_page($s); return $p ? array('url' => get_permalink($p), 'title' => get_the_title($p)) : null; };
  return array($i > 0 ? $mk($o[$i - 1]) : null, $i < count($o) - 1 ? $mk($o[$i + 1]) : null);
}

// Links written as href="kb:slug" point at that guide, wherever it lives.
function xclg_links($html) {
  return preg_replace_callback('/href="kb:([a-z0-9-]+)"/', function ($m) { return 'href="' . esc_url(xclg_url($m[1])) . '"'; }, $html);
}

function xclg_render_content($post) {
  if (!$post) return '';
  $html = apply_filters('the_content', $post->post_content);
  return xclg_links($html);
}

function xclg_sidebar($current) {
  $a = function ($slug, $label = null) use ($current) {
    $p = xclg_page($slug);
    if (!$p) return;
    printf('<a href="%s"%s>%s</a>', esc_url(get_permalink($p)), $slug === $current ? ' class="on" aria-current="page"' : '', esc_html($label ?: get_the_title($p)));
  };
  echo '<h4>Get going</h4>';
  $a('start');
  $a('learn', 'All guides');
  foreach (xclg_sections() as $s) {
    echo '<h4>' . esc_html($s[0]) . '</h4>';
    foreach ($s[1] as $slug) $a($slug);
  }
}

add_shortcode('xcl_kb_index', function () {
  $out = '<div class="xg-index">';
  foreach (xclg_sections() as $s) {
    $out .= '<section><h3>' . esc_html($s[0]) . '</h3>';
    foreach ($s[1] as $slug) {
      $p = xclg_page($slug);
      if (!$p) continue;
      $out .= sprintf('<a href="%s">%s<span>%s</span></a>', esc_url(get_permalink($p)), esc_html(get_the_title($p)), esc_html(has_excerpt($p) ? get_the_excerpt($p) : ''));
    }
    $out .= '</section>';
  }
  return $out . '</div>';
});

add_action('init', function () { add_post_type_support('page', 'excerpt'); });

add_filter('theme_page_templates', function ($templates) {
  $templates[XCL_HOME_TEMPLATE] = 'XCL Home (2026)';
  $templates[XCL_GUIDE_TEMPLATE] = 'XCL Guide';
  return $templates;
});

add_filter('template_include', function ($template) {
  if (!is_page()) return $template;
  $slug = get_page_template_slug(get_queried_object_id());
  if ($slug === XCL_HOME_TEMPLATE) return __DIR__ . '/home-template.php';
  if ($slug === XCL_GUIDE_TEMPLATE || in_array($slug, XCL_GUIDE_ALIASES, true)) return __DIR__ . '/guide-template.php';
  return $template;
}, 99);
