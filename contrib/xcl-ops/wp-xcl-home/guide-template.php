<?php
/*
 * Template Name: XCL Guide
 * Description: Knowledge base and Start here pages in the projectxcl.com design.
 */
if (!defined('ABSPATH')) exit;
$xh_logo_small = 'data:image/png;base64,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';
$xh_logo_big = 'data:image/png;base64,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';
$xh_favicon = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAAAwFBMVEUCDSoFyPsCEzEFqfkGuPsC+f0E1/0HiPcGl/kFJ04D5vwGSG0FNFcHaZIHltMHdpQGfPUGVnQHhLAIeakHhZcFOGoHWYwHidUHWK4HlbMHa6kHpM4EHEIHSI8GY3kGpLIHbNUHdtgIx9AFITwFLmcHQ1oGsr8GscAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAC3KUy/AAAAQHRSTlP/////////////////////////////////////////////////////AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAkGWCKwAAA05JREFUeNrtlmmTsyAMxyFSNAJatfaw7V7P9f2/4ZOAZ6Xb7tudzUxHp87/RyAHEeLHvpdh9YcfwBb5DMMHNDaq3+WbzYd9vI5TUhW4/r/csOVQ7chKK1ZOmLJ0rgSnlVIyWX2G3AM25Ut4uhsCFJpNAa3PhP0twAbd5nV4WRLgnEu2Gr1eqWZ1gr1uNwAWBDhrr5cFeECyBojXILOn8MzzGaFfnyFYa+/B+rR/ffgjEFVVvfwj/Yww+O+MMQgFval9LD5mV+LoDhPyQBj0pnfHuH0kikB6U73uRMiWnvBC/9P593r/CQ771jiIAHz8dsO+Txuda51Xs/X7/VAcZSYeApigPaHRc72AhOxwF/B3il0g6EqUera+QJUkqogBqs3SBXHKR8K4vsBCxT0YU2lB4NATYQr6xetVF6tWX04U/SVhsX+KCOuT7CKihF3In3LYL4qTXkag12O80G8JJ20nwkyf4L1W0RN0zgSotZZWUOpz+RifUYMePidoJgireXEDNetl/ZQ+nKTPHyIYHXwnwtN6T8hnBCss0i6e148EqYlQGTxL1YCb9PaRfiBQ/rhQOEo68RW9J/jYkQ9V6F/wJT1ZqD9yYR8AopO9/jmrB71AyVtoRHDAis5+TW/RKG7Exutb0akMv6RXCoHuQZP0+iRLHhPmevIfhT30eqcytgeEOl/oqf/DQXk9tZKEASk+oedi4hziEFAmKtJT/DB9SGgmPV8Hku8wIjR9P8A0+5yw0If0C4Sx6zEhTe8RyqBvVg1sKiAikD7dRlsa+stTN/OZZtXCAiE7Rtu6Xq4vuixKYHu7B9CzG6NTqiAC61eE97uAaSZw/gZCOCTL/IHtXQ+4kYwA531XV3E5LKMPdArZNjoe1KYq+olg0O+5GY8E4C/wfm2vx2hfsJWB5fphDvGEdPABANs2OoieuBUaYcm6af1AYH2WtogI0HEitPEypOrHhktgoQ8EDj/9Lscs3W4jyUj9k4cn6axc6UcCHT/4TNym19UBeD31L4zo6Vp/D4TjheUEOMY88COsCaPo/qYBE4FPcktp4AHX9RDuh2gFpm6aplsfElyPbHBlQKycoCEfzu3ja+NI8rdoQaMxIYvE5/cHtr9B/Nj3sv+VCC6u8BfcpQAAAABJRU5ErkJggg==';
$xg_post = get_queried_object();
$xg_slug = $xg_post ? $xg_post->post_name : '';
$xg_title = xclg_title($xg_post);
$xg_desc = xclg_excerpt($xg_post);
$xg_body = xclg_render_content($xg_post);
$xg_is_kb = xclg_in_kb($xg_slug);
list($xg_prev, $xg_next) = xclg_prev_next($xg_slug);
?>
<!doctype html>
<html <?php language_attributes(); ?>>
<head>
  <meta charset="<?php bloginfo('charset'); ?>">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="theme-color" content="#020d2a">
  <meta name="description" content="<?php echo esc_attr($xg_desc); ?>">
  <meta property="og:title" content="<?php echo esc_attr($xg_title); ?>">
  <meta property="og:description" content="<?php echo esc_attr($xg_desc); ?>">
  <link rel="icon" type="image/png" href="<?php echo $xh_favicon; ?>">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap">
  <?php $xclh_doc_title = $xg_title . ' · Project XCL'; add_filter('pre_get_document_title', function () use ($xclh_doc_title) { return $xclh_doc_title; }, 99); wp_head(); ?>
  <style>
:root{
  --bg:#020d2a;--bg2:#05163a;--surface:rgba(10,30,72,.55);--surface-solid:#0a1d45;
  --border:rgba(90,170,255,.14);--border-strong:rgba(90,190,255,.32);
  --text:#e7f0ff;--muted:#93a8cd;--faint:#5d7299;
  --cyan:#00e8ff;--blue:#1a7bff;--green:#2ee6a6;--red:#ff5d7a;
  --grad:linear-gradient(120deg,#00f0ff 0%,#12a8ff 50%,#1a6bff 100%);
  --radius:18px;--mono:'JetBrains Mono',ui-monospace,Menlo,Consolas,monospace;
}
html{scroll-behavior:smooth;scroll-padding-top:84px;-webkit-text-size-adjust:100%}
body.xclh{margin:0;background:var(--bg);color:var(--text);font:16px/1.6 'Inter',system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;-webkit-font-smoothing:antialiased;overflow-x:hidden}
body.xclh *,body.xclh *::before,body.xclh *::after{box-sizing:border-box}
body.xclh a{color:#4cc9ff;text-decoration:none;transition:color .15s ease}
body.xclh a:hover{color:var(--cyan)}
body.xclh h1,body.xclh h2,body.xclh h3,body.xclh h4{color:#fff;margin:0;letter-spacing:-.02em;line-height:1.15;font-family:inherit}
body.xclh p{margin:0}
.xh-grad{background:var(--grad);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;color:transparent}
.xh-bg{position:fixed;inset:0;z-index:-1;pointer-events:none;background:
  radial-gradient(900px 600px at 85% -10%,rgba(26,107,255,.25),transparent 60%),
  radial-gradient(800px 500px at 0% 10%,rgba(0,232,255,.14),transparent 60%),
  linear-gradient(180deg,var(--bg),var(--bg2))}
.xh-bg::after{content:'';position:absolute;inset:0;background-image:linear-gradient(rgba(120,180,255,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(120,180,255,.05) 1px,transparent 1px);background-size:48px 48px;-webkit-mask-image:linear-gradient(180deg,#000,transparent 65%);mask-image:linear-gradient(180deg,#000,transparent 65%)}
.xh-wrap{width:100%;max-width:1200px;margin:0 auto;padding:0 24px}

/* header */
.xh-header{position:sticky;top:0;z-index:100;background:rgba(2,13,42,.72);-webkit-backdrop-filter:saturate(160%) blur(14px);backdrop-filter:saturate(160%) blur(14px);border-bottom:1px solid var(--border)}
.admin-bar .xh-header{top:32px}
.xh-nav{display:flex;align-items:center;justify-content:space-between;height:68px}
.xh-brand{display:flex;align-items:center;gap:11px;color:#fff!important}
.xh-brand img{filter:drop-shadow(0 0 10px rgba(0,200,255,.45))}
.xh-brand-text{display:flex;flex-direction:column;line-height:1.15}
.xh-brand-text b{font-weight:800;font-size:1.02rem;letter-spacing:-.01em}
.xh-brand-text small{color:var(--muted);font-size:.72rem;font-weight:600;letter-spacing:.08em;text-transform:uppercase}
.xh-menu{display:flex;align-items:center;gap:4px}
.xh-menu a{color:var(--muted)!important;font-weight:500;font-size:.93rem;padding:8px 13px;border-radius:10px}
.xh-menu a:hover{color:#fff!important;background:rgba(90,170,255,.08)}
.xh-menu a.xh-btn{color:#021233!important;margin-left:8px}
.xh-menu-btn{display:none;width:42px;height:42px;border-radius:12px;border:1px solid var(--border-strong);background:transparent;cursor:pointer;flex-direction:column;align-items:center;justify-content:center;gap:5px;padding:0}
.xh-menu-btn span{display:block;width:18px;height:2px;background:#fff;border-radius:2px;transition:transform .2s ease,opacity .2s ease}
.xh-menu-open .xh-menu-btn span:nth-child(1){transform:translateY(7px) rotate(45deg)}
.xh-menu-open .xh-menu-btn span:nth-child(2){opacity:0}
.xh-menu-open .xh-menu-btn span:nth-child(3){transform:translateY(-7px) rotate(-45deg)}

/* buttons */
.xh-btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;height:48px;padding:0 24px;border-radius:13px;background:var(--grad);color:#021233!important;font-weight:700;font-size:.97rem;box-shadow:0 10px 28px -10px rgba(0,200,255,.7);transition:transform .15s ease,filter .15s ease;white-space:nowrap}
.xh-btn:hover{transform:translateY(-1px);filter:brightness(1.08);color:#021233!important}
.xh-btn-sm{height:38px;padding:0 16px;font-size:.88rem;border-radius:11px}
.xh-btn-ghost{background:rgba(255,255,255,.04);color:#fff!important;border:1px solid var(--border-strong);box-shadow:none}
.xh-btn-ghost:hover{background:rgba(90,170,255,.1);color:#fff!important}
.xh-actions{display:flex;flex-wrap:wrap;gap:12px}

/* hero */
.xh-hero{padding:72px 0 40px}
.xh-hero-grid{display:grid;grid-template-columns:1.1fr .9fr;gap:56px;align-items:center}
.xh-eyebrow{display:inline-flex;align-items:center;gap:10px;padding:6px 14px;border-radius:999px;border:1px solid var(--border-strong);background:rgba(0,200,255,.06);color:#bfe9ff;font-size:.8rem;font-weight:600;letter-spacing:.04em;margin-bottom:22px}
.xh-pulse{width:8px;height:8px;border-radius:50%;background:var(--green);display:inline-block;box-shadow:0 0 0 0 rgba(46,230,166,.6);animation:xhPulse 2s infinite}
@keyframes xhPulse{0%{box-shadow:0 0 0 0 rgba(46,230,166,.55)}70%{box-shadow:0 0 0 9px rgba(46,230,166,0)}100%{box-shadow:0 0 0 0 rgba(46,230,166,0)}}
.xh-hero h1{font-size:clamp(2.3rem,5vw,3.9rem);font-weight:800;letter-spacing:-.035em;line-height:1.04}
.xh-lead{margin-top:22px!important;font-size:1.12rem;color:var(--muted);max-width:560px}
.xh-lead strong{color:#fff;font-weight:600}
.xh-hero .xh-actions{margin-top:32px}
.xh-chips{list-style:none;padding:0;margin:28px 0 0;display:flex;flex-wrap:wrap;gap:8px}
.xh-chips li{font-size:.82rem;color:var(--muted);padding:6px 12px;border:1px solid var(--border);border-radius:999px;background:rgba(255,255,255,.02)}
.xh-chips b{color:#fff;font-weight:600}

/* layer stack visual */
.xh-stack{position:relative;display:flex;flex-direction:column;gap:0}
.xh-layer{position:relative;padding:20px 22px;border-radius:var(--radius);background:var(--surface);border:1px solid var(--border);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);box-shadow:0 20px 50px -25px rgba(0,0,0,.6)}
.xh-layer::before{content:'';position:absolute;left:0;right:0;top:0;height:2px;border-radius:var(--radius) var(--radius) 0 0;background:var(--grad);opacity:.8}
.xh-layer-l2{margin-left:36px}
.xh-layer-l1{margin-right:36px}
.xh-layer-top{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px}
.xh-tag{font-size:.7rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--cyan)}
.xh-live{display:inline-flex;align-items:center;gap:7px;font-size:.72rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--green)}
.xh-layer-name{font-size:1.4rem;font-weight:800;color:#fff;letter-spacing:-.02em}
.xh-layer-meta{color:var(--muted);font-size:.88rem;margin-top:2px}
.xh-layer-stat{display:flex;justify-content:space-between;align-items:baseline;margin-top:16px;padding-top:14px;border-top:1px solid var(--border);font-size:.85rem;color:var(--muted)}
.xh-layer-stat b{font-family:var(--mono);font-size:1.05rem;color:#fff;font-weight:500}
.xh-link{position:relative;height:150px;display:flex;align-items:center;justify-content:center}
.xh-link-line{position:absolute;top:0;bottom:0;left:50%;width:2px;transform:translateX(-50%);background:linear-gradient(180deg,rgba(0,232,255,.1),rgba(0,232,255,.7),rgba(26,107,255,.1));overflow:hidden}
.xh-link-line::after{content:'';position:absolute;left:-2px;width:6px;height:40px;border-radius:6px;background:var(--cyan);filter:blur(2px);animation:xhFlow 2.4s linear infinite}
@keyframes xhFlow{from{top:100%}to{top:-40px}}
.xh-node{position:relative;z-index:1;width:112px;height:112px;border-radius:30px;display:flex;align-items:center;justify-content:center;background:radial-gradient(circle at 50% 40%,#0c2a63,#041437);border:1px solid var(--border-strong);box-shadow:0 0 0 8px rgba(0,200,255,.05),0 0 60px rgba(0,180,255,.35)}
.xh-link-label{position:absolute;left:calc(50% + 72px);top:50%;transform:translateY(-50%);display:flex;flex-direction:column;font-size:.78rem;color:var(--muted);white-space:nowrap}
.xh-link-label span{font-weight:600;letter-spacing:.04em}
.xh-link-label b{color:#fff;font-family:var(--mono);font-weight:500;font-size:.85rem}

/* stats */
.xh-stats{margin-top:56px;display:grid;grid-template-columns:repeat(4,1fr);border:1px solid var(--border);border-radius:var(--radius);background:var(--surface);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);overflow:hidden}
.xh-stat{padding:20px 24px;border-right:1px solid var(--border)}
.xh-stat:last-child{border-right:0}
.xh-stat span{display:block;font-size:.74rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
.xh-stat b{display:block;margin-top:6px;font-size:1.45rem;font-weight:700;color:#fff;font-variant-numeric:tabular-nums;letter-spacing:-.01em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}

/* sections */
.xh-section{padding:80px 0}
.xh-head{max-width:680px;margin-bottom:40px}
.xh-head-row{max-width:none;display:flex;justify-content:space-between;align-items:flex-end;gap:24px}
.xh-head-row > div:first-child{max-width:640px}
.xh-kicker{display:inline-block;font-size:.76rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--cyan);margin-bottom:12px}
.xh-head h2{font-size:clamp(1.8rem,3.4vw,2.6rem);font-weight:800}
.xh-head p{margin-top:12px!important;color:var(--muted);font-size:1.05rem}
.xh-head-links{display:flex;gap:18px;flex-wrap:wrap;font-weight:600;font-size:.92rem}

/* ecosystem cards */
.xh-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.xh-card{position:relative;display:flex;flex-direction:column;padding:26px;border-radius:var(--radius);background:var(--surface);border:1px solid var(--border);color:var(--text)!important;-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);transition:transform .2s ease,border-color .2s ease,box-shadow .2s ease}
.xh-card:hover{transform:translateY(-3px);border-color:var(--border-strong);box-shadow:0 24px 50px -24px rgba(0,160,255,.45);color:var(--text)!important}
.xh-icon{width:44px;height:44px;border-radius:12px;display:flex;align-items:center;justify-content:center;background:linear-gradient(135deg,rgba(0,240,255,.16),rgba(26,107,255,.2));border:1px solid var(--border-strong);margin-bottom:18px}
.xh-icon svg{width:22px;height:22px;fill:none;stroke:var(--cyan);stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.xh-card-tag{font-size:.72rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--faint);margin-bottom:6px}
.xh-card h3{font-size:1.18rem;font-weight:700}
.xh-card p{margin-top:8px!important;color:var(--muted);font-size:.95rem;flex:1}
.xh-card-cta{margin-top:18px;font-weight:600;font-size:.92rem;color:#4cc9ff}
.xh-card:hover .xh-card-cta{color:var(--cyan)}

/* steps */
.xh-steps{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,1fr);gap:18px;counter-reset:none;position:relative}
.xh-steps li{position:relative;padding:24px;border-radius:var(--radius);background:var(--surface);border:1px solid var(--border)}
.xh-step-n{display:inline-block;font-family:var(--mono);font-size:.9rem;font-weight:500;color:var(--cyan);padding:4px 10px;border-radius:8px;background:rgba(0,232,255,.08);border:1px solid var(--border-strong);margin-bottom:16px}
.xh-steps h3{font-size:1.08rem;font-weight:700}
.xh-steps p{margin-top:6px!important;color:var(--muted);font-size:.93rem}
.xh-why{margin-top:22px;display:grid;grid-template-columns:1.2fr 1fr;gap:28px;align-items:center;padding:28px;border-radius:var(--radius);border:1px solid var(--border-strong);background:linear-gradient(120deg,rgba(0,240,255,.07),rgba(26,107,255,.1))}
.xh-why h3{font-size:1.25rem;font-weight:700}
.xh-why p{margin-top:8px!important;color:var(--muted)}
.xh-badges{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:8px;justify-content:flex-end}
.xh-badges li{font-size:.84rem;font-weight:600;color:#cfeaff;padding:7px 13px;border-radius:999px;background:rgba(2,13,42,.5);border:1px solid var(--border-strong)}

/* bridge */
.xh-bridge-grid{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:20px;align-items:start}
.xh-bridge-embed{min-width:0}
.xh-bridge-side{display:flex;flex-direction:column;gap:18px;position:sticky;top:96px}
.xh-liq,.xh-tips{padding:22px;border-radius:var(--radius);background:var(--surface);border:1px solid var(--border);transition:opacity .2s}
.xh-liq{border-color:var(--border-strong);position:relative;overflow:hidden}
.xh-liq::before{content:'';position:absolute;left:0;right:0;top:0;height:2px;background:var(--grad)}
.xh-liq-head{display:flex;justify-content:space-between;align-items:center;font-weight:700;color:#fff}
.xh-liq-pill{font-size:.72rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;padding:4px 10px;border-radius:999px;background:rgba(255,255,255,.06);color:var(--muted)}
.xh-liq-pill.xh-ok{background:rgba(46,230,166,.14);color:var(--green)}
.xh-liq-pill.xh-bad{background:rgba(255,93,122,.14);color:var(--red)}
.xh-liq-label{margin-top:18px;font-size:.74rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
.xh-liq-value{margin-top:4px;font-size:2rem;font-weight:800;color:#fff;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.xh-liq-sub{margin-top:4px;font-size:.8rem;color:var(--muted)}
.xh-liq-meta{margin-top:16px;padding-top:14px;border-top:1px solid var(--border);display:grid;gap:6px;font-size:.84rem}
.xh-liq-meta div{display:flex;justify-content:space-between;gap:10px}
.xh-liq-meta span{color:var(--muted)}
.xh-liq-meta b{color:#fff;font-weight:500;font-family:var(--mono);font-size:.8rem}
.xh-tips h3{font-size:1rem;font-weight:700}
.xh-tips ul{margin:12px 0 0;padding:0;list-style:none;display:grid;gap:10px}
.xh-tips li{position:relative;padding-left:22px;font-size:.9rem;color:var(--muted)}
.xh-tips li::before{content:'';position:absolute;left:2px;top:.55em;width:8px;height:8px;border-radius:50%;background:var(--grad)}

/* CTA */
.xh-cta{display:flex;justify-content:space-between;align-items:center;gap:32px;padding:44px;border-radius:24px;border:1px solid var(--border-strong);background:radial-gradient(600px 300px at 100% 0%,rgba(26,107,255,.35),transparent 70%),radial-gradient(500px 300px at 0% 100%,rgba(0,232,255,.18),transparent 70%),var(--surface-solid)}
.xh-cta h2{font-size:clamp(1.6rem,3vw,2.2rem);font-weight:800}
.xh-cta p{margin-top:10px!important;color:var(--muted);max-width:560px}

/* footer */
.xh-footer{border-top:1px solid var(--border);background:rgba(2,10,32,.75);padding-top:48px;margin-top:20px}
.xh-footer-grid{display:grid;grid-template-columns:1.6fr 1fr 1fr 1fr;gap:32px}
.xh-footer-brand p{margin-top:14px!important;color:var(--muted);font-size:.92rem;max-width:320px}
.xh-footer h4{font-size:.76rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--faint);margin-bottom:14px}
.xh-footer-grid > div:not(.xh-footer-brand) a{display:block;color:var(--muted);font-size:.93rem;padding:4px 0}
.xh-footer-grid > div:not(.xh-footer-brand) a:hover{color:var(--cyan)}
.xh-footer-bottom{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap;padding-top:22px;padding-bottom:28px;margin-top:40px;border-top:1px solid var(--border);font-size:.85rem;color:var(--faint)}
.xh-footer-bottom a{color:var(--muted)}

/* bridge plugin: blend with the theme without touching its behaviour */
#bridge .csb-wrap{border-radius:var(--radius)!important;border:1px solid var(--border-strong)!important;background:var(--surface-solid)!important;box-shadow:0 30px 60px -30px rgba(0,0,0,.6)!important;max-width:none!important;margin:0!important}

/* responsive */
@media (max-width:1024px){
  .xh-hero-grid{grid-template-columns:1fr;gap:48px}
  .xh-stack{max-width:520px;width:100%;margin:0 auto}
  .xh-grid{grid-template-columns:repeat(2,1fr)}
  .xh-steps{grid-template-columns:repeat(2,1fr)}
  .xh-bridge-grid{grid-template-columns:1fr}
  .xh-bridge-side{position:static;display:grid;grid-template-columns:1fr 1fr}
  .xh-footer-grid{grid-template-columns:1fr 1fr}
}
@media (max-width:860px){
  .xh-menu-btn{display:flex}
  .xh-menu{position:absolute;top:68px;left:12px;right:12px;flex-direction:column;align-items:stretch;gap:2px;padding:10px;border-radius:16px;background:var(--surface-solid);border:1px solid var(--border-strong);box-shadow:0 30px 60px -20px rgba(0,0,0,.7);opacity:0;visibility:hidden;transform:translateY(-8px);transition:opacity .18s ease,transform .18s ease,visibility .18s}
  .xh-menu-open .xh-menu{opacity:1;visibility:visible;transform:none}
  .xh-menu a{padding:12px 14px;font-size:1rem}
  .xh-menu a.xh-btn{margin:6px 0 0;height:46px}
  .xh-why{grid-template-columns:1fr}
  .xh-badges{justify-content:flex-start}
  .xh-head-row{flex-direction:column;align-items:flex-start}
  .xh-cta{flex-direction:column;align-items:flex-start;padding:32px}
}
@media (max-width:640px){
  body.xclh{font-size:15px}
  .xh-wrap{padding:0 16px}
  .xh-nav{height:62px}
  .xh-menu{top:62px}
  .xh-brand-text small{display:none}
  .xh-hero{padding:40px 0 24px}
  .xh-lead{font-size:1.02rem}
  .xh-actions .xh-btn{flex:1 1 100%}
  .xh-layer-l2,.xh-layer-l1{margin:0}
  .xh-link{height:120px}
  .xh-node{width:88px;height:88px;border-radius:24px}
  .xh-node img{width:66px;height:66px}
  .xh-link{height:auto;flex-direction:column;gap:12px;padding:28px 0}
  .xh-link-label{position:relative;left:auto;top:auto;transform:none;align-items:center;text-align:center;padding:6px 14px;border-radius:12px;background:var(--surface-solid);border:1px solid var(--border);z-index:1}
  #bridge .csb-header{flex-direction:column;align-items:stretch;gap:14px}
  #bridge .csb-actions{display:grid;grid-template-columns:1fr 1fr;gap:8px}
  #bridge .csb-actions .csb-btn{width:100%;margin:0}
  .xh-stats{grid-template-columns:1fr 1fr;margin-top:36px}
  .xh-stat{padding:16px;border-bottom:1px solid var(--border)}
  .xh-stat:nth-child(2n){border-right:0}
  .xh-stat:nth-last-child(-n+2){border-bottom:0}
  .xh-stat b{font-size:1.15rem}
  .xh-section{padding:56px 0}
  .xh-grid,.xh-steps{grid-template-columns:1fr}
  .xh-card{padding:22px}
  .xh-bridge-side{grid-template-columns:1fr}
  .xh-cta{padding:26px}
  .xh-footer-grid{grid-template-columns:1fr 1fr}
  .xh-footer-brand{grid-column:1/-1}
}
/* markets (ChaosSwap) */
.xh-mkt{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:22px;-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px)}
.xh-mkt-stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-bottom:16px}
.xh-mkt-stats div{background:rgba(2,13,42,.55);border:1px solid var(--border);border-radius:14px;padding:14px 16px}
.xh-mkt-stats span{display:block;font-size:.72rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.xh-mkt-stats b{font-size:1.45rem;font-weight:800;font-variant-numeric:tabular-nums}
.xh-mkt-stats small,.xh-mkt-table small{color:var(--muted);font-size:.78rem;font-weight:600}
.xh-mkt-scroll{overflow-x:auto}
.xh-mkt-table{width:100%;border-collapse:collapse;font-size:.95rem}
.xh-mkt-table th{text-align:left;font-size:.72rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);padding:10px 12px;border-bottom:1px solid var(--border)}
.xh-mkt-table td{padding:14px 12px;border-bottom:1px solid var(--border);font-variant-numeric:tabular-nums;white-space:nowrap}
.xh-mkt-table tr:last-child td{border-bottom:0}
.xh-mkt-table .r{text-align:right}
.xh-mkt-table .up{color:var(--green)}.xh-mkt-table .down{color:var(--red)}
.xh-mkt-table a{color:var(--cyan)!important;font-weight:600}
.xh-mkt-q{color:var(--muted)}
.xh-mkt-empty{color:var(--muted);text-align:center;padding:26px 12px!important;white-space:normal!important}
.xh-mkt-cta{display:flex;align-items:center;gap:16px;flex-wrap:wrap;margin-top:18px}
.xh-mkt-note{color:var(--faint);font-size:.85rem}
@media (max-width:640px){.xh-mkt{padding:16px}.xh-mkt-stats{grid-template-columns:1fr 1fr 1fr;gap:8px}.xh-mkt-stats div{padding:10px}.xh-mkt-stats b{font-size:1.05rem}.xh-hide-sm{display:none}.xh-mkt-table td,.xh-mkt-table th{padding:11px 8px}}

/* mine / transparency / safety (Dec 2026) */
.xh-code{margin-top:18px;border-radius:var(--radius);border:1px solid var(--border-strong);background:rgba(2,13,42,.7);overflow:hidden}
.xh-code-head{display:flex;justify-content:space-between;align-items:center;padding:10px 16px;border-bottom:1px solid var(--border);font-size:.78rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
.xh-code pre{margin:0;padding:16px;overflow-x:auto;background:none;border:0;color:#bfe9ff;font:500 .92rem/1.5 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;white-space:pre}
.xh-copy{cursor:pointer;font:600 .78rem/1 inherit;color:var(--cyan);background:none;border:1px solid var(--border-strong);border-radius:8px;padding:6px 10px}
.xh-steps a,.xh-why a:not(.xh-btn),.xh-safe a{color:var(--cyan)}
.xh-steps code,.xh-card code{font-size:.86em;padding:1px 6px;border-radius:6px;background:rgba(2,13,42,.6);color:#bfe9ff}
.xh-stats-6{grid-template-columns:repeat(6,1fr);margin-top:0;margin-bottom:22px}
.xh-stats-6 .xh-stat b{font-size:1.2rem}
.xh-fine{margin-top:12px!important;font-size:.8rem;color:var(--muted)}
.xh-safe{display:grid;grid-template-columns:1.2fr 1fr;gap:18px}
.xh-safe-card{padding:26px;border-radius:var(--radius);background:var(--surface);border:1px solid var(--border)}
.xh-safe-card h3{font-size:1.15rem;font-weight:700;margin-bottom:10px}
.xh-safe-card p{color:var(--muted);font-size:.95rem}
.xh-safe-tbl{width:100%;border-collapse:collapse;font-size:.93rem;margin:0}
.xh-safe-tbl td{padding:9px 6px;border:0;border-bottom:1px solid var(--border);vertical-align:top;color:var(--text);background:none}
.xh-safe-tbl td:first-child{color:var(--muted);white-space:nowrap;width:1%;padding-right:16px}
.xh-safe-rules{margin:14px 0 0;padding-left:18px;color:var(--muted);font-size:.9rem}
.xh-safe-rules li{margin:4px 0}
.xh-check{display:flex;gap:10px;margin-top:14px}
.xh-check input{flex:1;min-width:0;height:38px;padding:0 12px;border-radius:11px;border:1px solid var(--border-strong);background:rgba(2,13,42,.6);color:#fff;font:500 .9rem ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.xh-check-msg{margin-top:12px!important;font-size:.92rem;min-height:1.4em}
.xh-check-msg.ok{color:var(--green)}
.xh-check-msg.warn{color:#ffd27a}
.xh-check-msg.err{color:#ff8a8a}
@media (max-width:1024px){.xh-stats-6{grid-template-columns:repeat(3,1fr)}.xh-safe{grid-template-columns:1fr}.xh-footer-grid{grid-template-columns:1fr 1fr 1fr}}
@media (max-width:640px){.xh-stats-6{grid-template-columns:1fr 1fr}.xh-footer-grid{grid-template-columns:1fr 1fr}}
/* start-here banner + 6-col footer (Dec 2026) */
.xh-section-tight{padding:28px 0 8px}
.xh-starthere{display:flex;justify-content:space-between;align-items:center;gap:28px;padding:30px 34px;border-radius:22px;border:1px solid var(--border-strong);background:radial-gradient(500px 240px at 0% 0%,rgba(0,232,255,.16),transparent 70%),linear-gradient(120deg,rgba(26,107,255,.18),rgba(0,240,255,.06)),var(--surface-solid)}
.xh-starthere h2{font-size:clamp(1.4rem,2.6vw,1.9rem);font-weight:800}
.xh-starthere p{margin-top:8px!important;color:var(--muted);max-width:620px}
.xh-footer-grid{grid-template-columns:1.4fr repeat(4,1fr)}
.xh-social{margin-top:10px!important;font-weight:600}.xh-social a{display:inline!important;color:var(--cyan)!important}
@media (max-width:860px){.xh-starthere{flex-direction:column;align-items:flex-start;padding:24px}}
@media (prefers-reduced-motion:reduce){.xh-pulse,.xh-link-line::after{animation:none}html{scroll-behavior:auto}}
  
/* knowledge base */
.xg-page{padding:44px 0 72px}
.xg-grid{display:grid;grid-template-columns:250px 1fr;gap:48px;align-items:start}
.xg-side{position:sticky;top:92px;padding:20px;border-radius:var(--radius);background:var(--surface);border:1px solid var(--border);font-size:.92rem}
.xg-side h4{font-size:.72rem;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);margin:16px 0 6px!important}
.xg-side h4:first-child{margin-top:0!important}
.xg-side a{display:block;padding:5px 10px;margin:0 -10px;border-radius:9px;color:#cfe3ff}
.xg-side a:hover{background:rgba(90,170,255,.08);color:#fff}
.xg-side a.on{background:rgba(0,232,255,.1);color:var(--cyan);font-weight:600}
.xg-crumbs{font-size:.85rem;color:var(--muted);margin-bottom:14px}
.xg-crumbs a{color:var(--muted)}
.xg-art{max-width:760px;min-width:0}
.xg-art h1{font-size:clamp(2rem,4vw,2.7rem);font-weight:800}
.xg-sum{margin-top:10px!important;color:var(--muted);font-size:1.08rem}
.xg-body{margin-top:28px;font-size:1.02rem;line-height:1.7;color:#d6e4fb}
.xg-body h2{font-size:1.45rem;font-weight:800;margin:36px 0 10px!important}
.xg-body h3{font-size:1.15rem;font-weight:700;margin:0 0 6px!important}
.xg-body p,.xg-body ul,.xg-body ol,.xg-body table,.xg-body pre{margin:0 0 16px!important}
.xg-body ul,.xg-body ol{padding-left:22px}
.xg-body li{margin:6px 0}
.xg-body a:not(.xg-btn){color:var(--cyan);text-decoration:underline;text-underline-offset:3px;text-decoration-color:rgba(0,232,255,.35)}
.xg-body code{font-family:var(--mono);font-size:.88em;padding:2px 6px;border-radius:6px;background:rgba(2,13,42,.7);border:1px solid var(--border);color:#bfe9ff;word-break:break-all}
.xg-body pre{padding:16px;border-radius:14px;background:rgba(2,13,42,.8);border:1px solid var(--border-strong);overflow-x:auto;font:500 .9rem/1.55 var(--mono);color:#bfe9ff;white-space:pre}
.xg-body table{width:100%;border-collapse:collapse;font-size:.95rem;border:1px solid var(--border);border-radius:12px;overflow:hidden;display:table}
.xg-body th,.xg-body td{padding:10px 14px;border:0;border-bottom:1px solid var(--border);text-align:left;vertical-align:top;background:none;color:inherit}
.xg-body th{font-size:.75rem;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);background:rgba(10,30,72,.5)}
.xg-body tr:last-child td{border-bottom:0}
.xg-lead{font-size:1.12rem;color:#e7f0ff}
.xg-note{margin:22px 0!important;padding:16px 18px;border-radius:14px;border:1px solid var(--border-strong);background:linear-gradient(120deg,rgba(0,240,255,.07),rgba(26,107,255,.1))}
.xg-btn{display:inline-flex;align-items:center;height:40px;padding:0 18px;margin:4px 6px 4px 0;border-radius:11px;background:var(--grad);color:#021233!important;font-weight:700;font-size:.92rem;text-decoration:none!important}
.xg-btn-ghost{background:rgba(255,255,255,.04);color:#fff!important;border:1px solid var(--border-strong)}
.xg-journey{list-style:none;padding:0!important;counter-reset:j;display:grid;gap:14px}
.xg-journey li{counter-increment:j;position:relative;margin:0;padding:22px 22px 14px 76px;border-radius:var(--radius);background:var(--surface);border:1px solid var(--border)}
.xg-journey li::before{content:counter(j);position:absolute;left:22px;top:20px;width:36px;height:36px;border-radius:11px;display:flex;align-items:center;justify-content:center;font-weight:800;color:#021233;background:var(--grad)}
.xg-journey p{margin:0 0 8px!important}
.xg-index{display:grid;grid-template-columns:repeat(2,1fr);gap:16px;margin-top:8px}
.xg-index section{padding:20px 22px;border-radius:var(--radius);background:var(--surface);border:1px solid var(--border)}
.xg-index h3{font-size:1.05rem!important;margin-bottom:8px!important}
.xg-index a{display:block;padding:7px 0;border-top:1px solid var(--border);text-decoration:none!important;color:#fff!important}
.xg-index a span{display:block;font-size:.86rem;color:var(--muted)}
.xg-pn{display:flex;justify-content:space-between;gap:14px;margin-top:40px;padding-top:22px;border-top:1px solid var(--border)}
.xg-pn a{flex:1;padding:14px 18px;border-radius:14px;border:1px solid var(--border);background:var(--surface);color:#fff!important}
.xg-pn a small{display:block;font-size:.74rem;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
.xg-pn a.next{text-align:right}
@media (max-width:960px){.xg-grid{grid-template-columns:1fr}.xg-side{position:static;order:2}.xg-index{grid-template-columns:1fr}}
@media (max-width:640px){.xg-journey li{padding:20px 18px 12px 64px}.xg-journey li::before{left:16px}}
</style>
</head>
<body <?php body_class('xclh'); ?>>
<div class="xh-bg" aria-hidden="true"></div>

<header class="xh-header" id="top">
  <div class="xh-wrap xh-nav">
    <a class="xh-brand" href="<?php echo esc_url(home_url('/')); ?>" aria-label="Project Excelsior home">
      <img src="<?php echo $xh_logo_small; ?>" alt="" width="34" height="34">
      <span class="xh-brand-text"><b>Project Excelsior</b><small>XCL &middot; scrypt proof-of-work</small></span>
    </a>
    <button class="xh-menu-btn" type="button" aria-expanded="false" aria-controls="xh-menu" aria-label="Menu">
      <span></span><span></span><span></span>
    </button>
    <nav class="xh-menu" id="xh-menu">
      <a href="<?php echo esc_url(xclg_url('start')); ?>">Start here</a>
      <a href="<?php echo esc_url(xclg_url('learn')); ?>">Learn</a>
      <a href="<?php echo esc_url(home_url('/')); ?>#mine">Mine</a>
      <a href="<?php echo esc_url(home_url('/')); ?>#use">Use XCL</a>
      <a href="<?php echo esc_url(home_url('/')); ?>#transparency">Transparency</a>
      <a href="https://explorer.projectxcl.com/" target="_blank" rel="noopener">Explorer</a>
      <a class="xh-btn xh-btn-sm" href="<?php echo esc_url(xclg_url('start')); ?>">Start here</a>
    </nav>
  </div>
</header>

<main class="xg-page">
  <div class="xh-wrap xg-grid">
    <aside class="xg-side" aria-label="Knowledge base">
      <?php xclg_sidebar($xg_slug); ?>
    </aside>
    <article class="xg-art">
      <div class="xg-crumbs"><a href="<?php echo esc_url(home_url('/')); ?>">Home</a><?php if ($xg_is_kb && $xg_slug !== 'learn') : ?> / <a href="<?php echo esc_url(xclg_url('learn')); ?>">Knowledge base</a><?php endif; ?></div>
      <h1><?php echo esc_html($xg_title); ?></h1>
      <?php if ($xg_desc) : ?><p class="xg-sum"><?php echo esc_html($xg_desc); ?></p><?php endif; ?>
      <div class="xg-body"><?php echo $xg_body; ?></div>
      <?php if ($xg_prev || $xg_next) : ?>
      <nav class="xg-pn">
        <?php if ($xg_prev) : ?><a href="<?php echo esc_url($xg_prev['url']); ?>"><small>Previous</small><?php echo esc_html($xg_prev['title']); ?></a><?php else : ?><span></span><?php endif; ?>
        <?php if ($xg_next) : ?><a class="next" href="<?php echo esc_url($xg_next['url']); ?>"><small>Next</small><?php echo esc_html($xg_next['title']); ?></a><?php endif; ?>
      </nav>
      <?php endif; ?>
    </article>
  </div>
</main>

<footer class="xh-footer">
  <div class="xh-wrap xh-footer-grid">
    <div class="xh-footer-brand">
      <a class="xh-brand" href="<?php echo esc_url(home_url('/')); ?>"><img src="<?php echo $xh_logo_small; ?>" alt="" width="30" height="30"><span class="xh-brand-text"><b>Project Excelsior</b><small>XCL &middot; scrypt proof-of-work</small></span></a>
      <p>The scrypt coin where your home miner still matters. 0% fee pool, no dev fee, open books.</p>
      <p class="xh-social"><a href="https://t.me/projectxcl" target="_blank" rel="noopener">Telegram</a> &middot; <a href="https://discord.gg/yc9zTTuB73" target="_blank" rel="noopener">Discord</a> &middot; <a href="https://x.com/ProjectXCL" target="_blank" rel="noopener">X</a> &middot; <a href="https://github.com/projectxcl" target="_blank" rel="noopener">GitHub</a></p>
      <p class="xh-tracked" style="margin-top:14px"><a href="https://miningchamp.com/coin/project-excelsior" target="_blank" rel="noopener noreferrer" title="Tracked on MiningChamp"><img src="https://miningchamp.com/brand/badge-tracked-dark.svg" alt="Tracked on MiningChamp" height="44" style="height:44px;width:auto"></a></p>
    </div>
    <div>
      <h4>Learn</h4>
      <a href="<?php echo esc_url(xclg_url('start')); ?>">Start here</a>
      <a href="<?php echo esc_url(xclg_url('learn')); ?>">Knowledge base</a>
      <a href="<?php echo esc_url(xclg_url('staying-safe')); ?>">Staying safe</a>
      <a href="<?php echo esc_url(xclg_url('faq')); ?>">FAQ</a>
    </div>
    <div>
      <h4>Mine &amp; earn</h4>
      <a href="https://pool.projectxcl.com/" target="_blank" rel="noopener">Mining pool</a>
      <a href="https://faucet.projectxcl.com/" target="_blank" rel="noopener">XCL faucet</a>
      <a href="https://community.projectxcl.com/#bounties" target="_blank" rel="noopener">Bounties</a>
      <a href="https://github.com/projectxcl/projectxcl/releases/latest" target="_blank" rel="noopener">Download XCL Core</a>
    </div>
    <div>
      <h4>Use XCL</h4>
      <a href="<?php echo esc_url(xclg_url('wallets')); ?>">Wallets</a>
      <a href="https://dex.gleec.com/" target="_blank" rel="noopener">Trade on the Gleec DEX</a>
      <a href="https://pay.projectxcl.com/" target="_blank" rel="noopener">Pay with XCL</a>
      <a href="https://community.projectxcl.com/" target="_blank" rel="noopener">Transparency</a>
    </div>
    <div>
      <h4>Explore</h4>
      <a href="https://explorer.projectxcl.com/" target="_blank" rel="noopener">XCL Explorer</a>
      <a href="<?php echo esc_url(xclg_url('tip-bot')); ?>">Tip bot wind-down</a>
      <a href="<?php echo esc_url(xclg_url('bridge')); ?>">Unwrap wXCL</a>
      <a href="https://github.com/projectxcl" target="_blank" rel="noopener">GitHub</a>
      <a href="https://projectxcl.com/?page_id=123">Terms &amp; Disclaimer</a>
      <a href="https://projectxcl.com/?page_id=3">Privacy Policy</a>
      <a href="https://projectxcl.com/?page_id=211">Careers</a>
    </div>
  </div>
  <div class="xh-wrap xh-footer-bottom">
<?php $xclh_winddown = $xg_post && in_array((int) $xg_post->ID, array(86, 147, 149), true); ?>
<?php if ($xclh_winddown) : ?>
    <span>&copy; <?php echo esc_html(wp_date('Y')); ?> MemeCoins, LLC. The tip bot and the XCL to wXCL bridge are operated by MemeCoins, LLC. <a href="https://projectxcl.com/?page_id=123">Terms</a> &middot; <a href="https://projectxcl.com/?page_id=3">Privacy</a></span>
<?php else : ?>
    <span>&copy; <?php echo esc_html(wp_date('Y')); ?> MemeCoins, LLC. Project XCL is operated by Project XCL, LLC under license. <a href="https://projectxcl.com/?page_id=123">Terms</a> &middot; <a href="https://projectxcl.com/?page_id=3">Privacy</a> &middot; <a href="mailto:legal@projectxcl.com">Contact</a></span>
<?php endif; ?>
    <a href="#top">Back to top &uarr;</a>
  </div>
</footer>

<script>
(function () {
  var btn = document.querySelector('.xh-menu-btn'), menu = document.getElementById('xh-menu');
  if (btn && menu) {
    btn.addEventListener('click', function () { var o = document.body.classList.toggle('xh-menu-open'); btn.setAttribute('aria-expanded', o ? 'true' : 'false'); });
    menu.addEventListener('click', function (e) { if (e.target.tagName === 'A') document.body.classList.remove('xh-menu-open'); });
  }
})();
</script>
<?php wp_footer(); ?>
</body>
</html>
