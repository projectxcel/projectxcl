<?php
if (!defined('ABSPATH')) exit;
function xcl_setup(){add_theme_support('title-tag');add_theme_support('post-thumbnails');add_theme_support('html5',array('search-form','comment-form','comment-list','gallery','caption','style','script'));add_theme_support('custom-logo');}
add_action('after_setup_theme','xcl_setup');
function xcl_assets(){wp_enqueue_style('xcl-main',get_stylesheet_uri(),array(),'1.3.0');wp_enqueue_script('xcl-ui',get_template_directory_uri().'/assets/site.js',array(),'1.3.0',true);}
add_action('wp_enqueue_scripts','xcl_assets');
function xcl_url($slug){$p=get_page_by_path($slug);return $p?get_permalink($p):home_url('/'.$slug.'/');}
function xcl_link($url,$label,$class='btn btn-ghost') {return '<a class="'.esc_attr($class).'" href="'.esc_url($url).'"'.(strpos($url,'https://')===0?' target="_blank" rel="noopener noreferrer"':'').'>'.esc_html($label).' <span aria-hidden="true">↗</span></a>';}
function xcl_make_pages(){
$pages=array(
'about-xcl'=>array('About XCL','The original Project Excelsior blockchain and its ongoing development.'),
'development'=>array('Development Updates','Core improvements, project news, and future release information.'),
'mobile-wallet'=>array('Mobile Wallet','Access XCL wallet information and source code.'),
'downloads'=>array('Downloads & Resources','Verified official project channels and repositories.'),
'official-notice'=>array('Official Project Notice','Project identity, version clarification, and independence.'),
);
foreach($pages as $slug=>$data){if(!get_page_by_path($slug)){wp_insert_post(array('post_type'=>'page','post_status'=>'publish','post_title'=>$data[0],'post_name'=>$slug,'post_content'=>$data[1]));}}
$home=get_page_by_path('xcl-home');if(!$home){$id=wp_insert_post(array('post_type'=>'page','post_status'=>'publish','post_title'=>'Home','post_name'=>'xcl-home','post_content'=>'Official Project Excelsior homepage.'));}else{$id=$home->ID;}
if(!is_wp_error($id)){update_option('show_on_front','page');update_option('page_on_front',$id);}
}
add_action('after_switch_theme','xcl_make_pages');

/* Old 2023 legal pages (privacy, disclaimer, copyright, proprietary rights) now point to the current Terms and Privacy on projectxcl.com. */
function xcl_old_legal_redirects(){
  if (!is_page()) return;
  $map = array(
    'privacy-policy-2'   => 'https://projectxcl.com/?page_id=3',
    'disclaimer'         => 'https://projectxcl.com/?page_id=123',
    'copyright-notice'   => 'https://projectxcl.com/?page_id=123',
    'proprietary-rights' => 'https://projectxcl.com/?page_id=123',
  );
  $slug = get_post_field('post_name', get_queried_object_id());
  if (isset($map[$slug])) { wp_redirect($map[$slug], 301); exit; }
}
add_action('template_redirect','xcl_old_legal_redirects');
