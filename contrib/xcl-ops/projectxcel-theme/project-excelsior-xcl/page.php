<?php get_header(); while(have_posts()):the_post(); $slug=get_post_field('post_name',get_the_ID());
$leads=array('about-xcl'=>'How Project Excelsior became XCL.','development'=>'Where development happens now.','mobile-wallet'=>'XCL on your phone.','downloads'=>'Official software and where to get it.','official-notice'=>'One project. One blockchain. One XCL.'); ?>
<section class="page-hero"><div class="wrap"><div class="eyebrow">Project Excelsior / XCL</div><h1><?php echo $slug==='about-xcl' ? 'History' : esc_html(get_the_title()); ?></h1><?php if(isset($leads[$slug])): ?><p class="lead"><?php echo esc_html($leads[$slug]); ?></p><?php endif; ?></div></section>
<section class="section"><div class="wrap prose">
<?php if($slug==='about-xcl'): ?>
<p>Project Excelsior (XCL) is an independent proof-of-work cryptocurrency. This page tells the story of how it got here. For everything current, visit <a href="https://projectxcl.com/">projectxcl.com</a>.</p>
<?php get_template_part('timeline'); ?>
<h2>Where things stand</h2><p>Most coins mined so far were mined by the founder. That's why holdings are published openly, 100,000 XCL was set aside in a public community wallet, and the mining pool charges no fee. You can check every number on the <a href="https://community.projectxcl.com/">transparency page</a>.</p>
<p><a class="btn btn-main" href="https://projectxcl.com/?page_id=138">Start here on projectxcl.com ↗</a></p>
<?php elseif($slug==='development'): ?>
<p>Development is open on GitHub, and news is posted on X and in the Telegram group.</p>
<div class="resource"><h3>XCL Core</h3><p>The node and desktop wallet. Version 0.21.6 added per-block difficulty adjustment (LWMA), new seed nodes, and builds for Windows, Mac and Linux. Version 0.21.7 added stall protection, so the chain keeps moving if a large miner leaves.</p><a href="https://github.com/projectxcel/projectxcl">github.com/projectxcel/projectxcl ↗</a></div>
<div class="resource"><h3>Network services</h3><p>The pool, faucet, tip bot, Pay with XCL and the transparency scripts are open source too, in the same repository under <code>contrib/xcl-ops</code>.</p></div>
<div class="resource"><h3>News</h3><p>Follow <a href="https://x.com/ProjectXCL">@ProjectXCL</a> and join <a href="https://t.me/projectxcl">t.me/projectxcl</a> or <a href="https://discord.gg/yc9zTTuB73">our Discord</a>.</p></div>
<?php $updates=new WP_Query(array('post_type'=>'post','post_status'=>'publish','posts_per_page'=>6)); if($updates->have_posts()): ?><h2>Updates</h2><?php while($updates->have_posts()):$updates->the_post(); ?><article class="post"><time datetime="<?php echo esc_attr(get_the_date('c')); ?>"><?php echo esc_html(get_the_date()); ?></time><h3><a href="<?php the_permalink(); ?>"><?php the_title(); ?></a></h3><?php the_excerpt(); ?></article><?php endwhile; wp_reset_postdata(); endif; ?>
<?php elseif($slug==='mobile-wallet'): ?>
<p>XCL Wallet is a non-custodial app for Android. Your recovery phrase and keys stay on your phone. It handles XCL and ChaosSnail, and its source code is public.</p>
<p><a class="btn btn-main" href="https://github.com/projectxcel/androidwallet/releases">Download the APK ↗</a> <a class="btn btn-ghost" href="https://github.com/projectxcel/androidwallet">Source code ↗</a></p>
<p class="muted small">The app isn't on Google Play yet, so Android will ask you to allow installing it. An iPhone version is planned. Write down your 12-word recovery phrase and keep it offline.</p>
<?php elseif($slug==='downloads'): ?>
<div class="resource"><h3>XCL Core (Windows, Mac, Linux)</h3><p>The full node and desktop wallet.</p><a href="https://github.com/projectxcel/projectxcl/releases/latest">Latest release ↗</a></div>
<div class="resource"><h3>XCL Wallet (Android)</h3><p>The mobile wallet for XCL and ChaosSnail.</p><a href="https://github.com/projectxcel/androidwallet/releases">Releases ↗</a></div>
<div class="resource"><h3>Guides</h3><p>Setup, mining, the faucet, the bridge and staying safe.</p><a href="https://projectxcl.com/?page_id=139">Knowledge base ↗</a></div>
<p class="muted small">Only download XCL software from github.com/projectxcel. Releases are published by the projectxcel account.</p>
<?php elseif($slug==='official-notice'): ?>
<h2>One XCL</h2><p>Project Excelsior (XCL) is a single, independent blockchain project. The XCL coin launched on April 8, 2025. V1 and V2 were testnets, not separate coins. The earlier BNB Smart Chain and Polygon tokens are separate from the XCL coin.</p>
<h2>Official channels</h2><div class="grid channels">
<div class="card"><h3>Main website</h3><p>Guides, mining, wallets, the bridge and live network data.</p><a href="https://projectxcl.com/">projectxcl.com ↗</a></div>
<div class="card"><h3>Telegram</h3><p>Community group, the team account and the tip bot.</p><a href="https://t.me/projectxcl" target="_blank" rel="noopener">t.me/projectxcl ↗</a><br><a href="https://t.me/Projectxcldev" target="_blank" rel="noopener">@Projectxcldev ↗</a><br><a href="https://t.me/XCLTIPBOT" target="_blank" rel="noopener">@XCLTIPBOT ↗</a></div><div class="card"><h3>Discord</h3><p>Community server with the XCL Tip Bot and private support tickets.</p><a href="https://discord.gg/yc9zTTuB73" target="_blank" rel="noopener">discord.gg/yc9zTTuB73 ↗</a></div>
<div class="card"><h3>X and GitHub</h3><p>News, and all open-source code and releases.</p><a href="https://x.com/ProjectXCL" target="_blank" rel="noopener">@ProjectXCL ↗</a><br><a href="https://github.com/projectxcel" target="_blank" rel="noopener">github.com/projectxcel ↗</a></div>
</div>
<p class="muted small">Official websites: projectxcl.com and its subdomains (pool, faucet, community, pay, explorer), projectxcel.com (this site), projectxcl.ai and chaossnail.com. Anything else using the XCL name is not affiliated. No one from XCL will ever message you first or ask for your recovery phrase.</p>
<p>Read more about avoiding scams in <a href="https://projectxcl.com/?page_id=151">Staying safe</a>.</p>
<?php else: the_content(); endif; ?>
</div></section>
<?php endwhile;get_footer(); ?>
