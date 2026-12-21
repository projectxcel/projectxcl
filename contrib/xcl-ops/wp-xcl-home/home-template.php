<?php
/*
 * Template Name: XCL Home (2026)
 * Description: Redesigned homepage for Project Excelsior (XCL) + ChaosSnail L2. Same bridge plugin embed and liquidity feed as the original landing template.
 */
if (!defined('ABSPATH')) exit;
/**
 * Enqueue and localize the Chaos Snail Bridge plugin assets (copied unchanged from template-xcl-landing.php).
 */
add_action('wp_enqueue_scripts', function () {
  $plugin_main = 'chaos-snail-bridge/chaos-snail-bridge.php';
  $plugin_file_abs = WP_PLUGIN_DIR . '/' . $plugin_main;
  $bridge_css = plugins_url('assets/bridge.css', $plugin_file_abs);
  $bridge_js = plugins_url('assets/bridge.js', $plugin_file_abs);
  wp_enqueue_style('csb-bridge-css', $bridge_css, [], null);
  wp_enqueue_script(
    'ethers-v5',
    'https://cdn.jsdelivr.net/npm/ethers@5.7.2/dist/ethers.umd.min.js',
    [],
    '5.7.2',
    true
  );
  wp_enqueue_script(
    'csb-bridge-js',
    $bridge_js,
    ['ethers-v5'],
    null,
    true
  );
  $saved = get_option('csb_bridge_options', []);
  $defaults = [
    'api_base' => 'https://api.projectxcl.com',
    'bridge_contract' => '',
    'wxcl_token' => '',
    'chain_id' => 13371337,
    'rpc_url' => '',
    'explorer_url' => '',
  ];
  $options = array_merge($defaults, is_array($saved) ? $saved : []);
  wp_localize_script('csb-bridge-js', 'CSB_BRIDGE', [
    'api' => [
      'base' => rtrim($options['api_base'], '/'),
      'depositAddressPath' => '/v1/deposit-address'
    ],
    'chain' => [
      'chainId' => (int) $options['chain_id'],
      'rpcUrl' => $options['rpc_url'],
      'explorerUrl' => $options['explorer_url'],
    ],
    'contracts' => [
      'bridge' => $options['bridge_contract'],
      'wxcl' => $options['wxcl_token'],
    ],
    'ui' => [
      'brand' => 'Chaos Snail Bridge',
      'tagline' => 'Slow. Chaotic. Unstoppable. • XCL ↔ wXCL (Chaos Snail)',
    ],
  ]);
}, 20);

$xh_logo_small = 'data:image/png;base64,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';
$xh_logo_big = 'data:image/png;base64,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';
$xh_favicon = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAAAwFBMVEUCDSoFyPsCEzEFqfkGuPsC+f0E1/0HiPcGl/kFJ04D5vwGSG0FNFcHaZIHltMHdpQGfPUGVnQHhLAIeakHhZcFOGoHWYwHidUHWK4HlbMHa6kHpM4EHEIHSI8GY3kGpLIHbNUHdtgIx9AFITwFLmcHQ1oGsr8GscAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAC3KUy/AAAAQHRSTlP/////////////////////////////////////////////////////AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAkGWCKwAAA05JREFUeNrtlmmTsyAMxyFSNAJatfaw7V7P9f2/4ZOAZ6Xb7tudzUxHp87/RyAHEeLHvpdh9YcfwBb5DMMHNDaq3+WbzYd9vI5TUhW4/r/csOVQ7chKK1ZOmLJ0rgSnlVIyWX2G3AM25Ut4uhsCFJpNAa3PhP0twAbd5nV4WRLgnEu2Gr1eqWZ1gr1uNwAWBDhrr5cFeECyBojXILOn8MzzGaFfnyFYa+/B+rR/ffgjEFVVvfwj/Yww+O+MMQgFval9LD5mV+LoDhPyQBj0pnfHuH0kikB6U73uRMiWnvBC/9P593r/CQ771jiIAHz8dsO+Txuda51Xs/X7/VAcZSYeApigPaHRc72AhOxwF/B3il0g6EqUera+QJUkqogBqs3SBXHKR8K4vsBCxT0YU2lB4NATYQr6xetVF6tWX04U/SVhsX+KCOuT7CKihF3In3LYL4qTXkag12O80G8JJ20nwkyf4L1W0RN0zgSotZZWUOpz+RifUYMePidoJgireXEDNetl/ZQ+nKTPHyIYHXwnwtN6T8hnBCss0i6e148EqYlQGTxL1YCb9PaRfiBQ/rhQOEo68RW9J/jYkQ9V6F/wJT1ZqD9yYR8AopO9/jmrB71AyVtoRHDAis5+TW/RKG7Exutb0akMv6RXCoHuQZP0+iRLHhPmevIfhT30eqcytgeEOl/oqf/DQXk9tZKEASk+oedi4hziEFAmKtJT/DB9SGgmPV8Hku8wIjR9P8A0+5yw0If0C4Sx6zEhTe8RyqBvVg1sKiAikD7dRlsa+stTN/OZZtXCAiE7Rtu6Xq4vuixKYHu7B9CzG6NTqiAC61eE97uAaSZw/gZCOCTL/IHtXQ+4kYwA531XV3E5LKMPdArZNjoe1KYq+olg0O+5GY8E4C/wfm2vx2hfsJWB5fphDvGEdPABANs2OoieuBUaYcm6af1AYH2WtogI0HEitPEypOrHhktgoQ8EDj/9Lscs3W4jyUj9k4cn6axc6UcCHT/4TNym19UBeD31L4zo6Vp/D4TjheUEOMY88COsCaPo/qYBE4FPcktp4AHX9RDuh2gFpm6aplsfElyPbHBlQKycoCEfzu3ja+NI8rdoQaMxIYvE5/cHtr9B/Nj3sv+VCC6u8BfcpQAAAABJRU5ErkJggg==';
?>
<!doctype html>
<html <?php language_attributes(); ?>>
<head>
  <meta charset="<?php bloginfo('charset'); ?>">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="theme-color" content="#020d2a">
  <title>Project Excelsior (XCL) + ChaosSnail L2</title>
  <meta name="description" content="Project Excelsior (XCL) is a proof-of-work base chain. ChaosSnail is its EVM Layer 2. Explorers, faucet, name service and the XCL to wXCL bridge in one place.">
  <meta property="og:title" content="Project Excelsior (XCL) + ChaosSnail L2">
  <meta property="og:description" content="Mine it on XCL. Build with it on ChaosSnail. Explorers, faucet and the 1:1 wXCL bridge.">
  <link rel="icon" type="image/png" href="<?php echo $xh_favicon; ?>">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap">
  <?php wp_head(); ?>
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
.xh-story{max-width:720px}
.xh-story p{margin:0 0 16px!important;font-size:1.05rem;line-height:1.7;color:var(--muted)}
.xh-story p strong{color:#fff;font-weight:600}
.xh-story .xh-story-cta{color:#fff;font-weight:600}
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
.xh-mkt-stats small{display:block;margin-top:4px;line-height:1.35}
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
  </style>
</head>
<body <?php body_class('xclh'); ?>>
<div class="xh-bg" aria-hidden="true"></div>

<header class="xh-header" id="top">
  <div class="xh-wrap xh-nav">
    <a class="xh-brand" href="<?php echo esc_url(home_url('/')); ?>" aria-label="Project Excelsior home">
      <img src="<?php echo $xh_logo_small; ?>" alt="" width="34" height="34">
      <span class="xh-brand-text"><b>Project Excelsior</b><small>XCL &middot; ChaosSnail L2</small></span>
    </a>
    <button class="xh-menu-btn" type="button" aria-expanded="false" aria-controls="xh-menu" aria-label="Menu">
      <span></span><span></span><span></span>
    </button>
    <nav class="xh-menu" id="xh-menu">
      <a href="<?php echo esc_url(xclg_url('start')); ?>">Start here</a>
      <a href="<?php echo esc_url(xclg_url('learn')); ?>">Learn</a>
      <a href="#story">Our story</a>
      <a href="#mine">Mine</a>
      <a href="#use">Use XCL</a>
      <a href="#market">Market</a>
      <a href="#transparency">Transparency</a>
      <a href="#bridge">Bridge</a>
      <a href="https://explorer.projectxcl.com/" target="_blank" rel="noopener">Explorer</a>
      <a class="xh-btn xh-btn-sm" href="<?php echo esc_url(xclg_url('start')); ?>">Start here</a>
    </nav>
  </div>
</header>

<main>
  <!-- HERO -->
  <section class="xh-hero" id="what">
    <div class="xh-wrap xh-hero-grid">
      <div class="xh-hero-copy">
        <div class="xh-eyebrow"><span class="xh-pulse"></span>Scrypt proof-of-work &middot; 0% fee pool &middot; open books</div>
        <h1>The scrypt coin where<br><span class="xh-grad">your home miner still matters.</span></h1>
        <p class="xh-lead">
          On Litecoin and Dogecoin, warehouses full of machines set the pace. On <strong>Project Excelsior (XCL)</strong>,
          a single Mini DOGE on your desk is a real part of the network. Fair to mine, open about who holds what, and built
          to be used, including on <strong>ChaosSnail</strong>, its EVM Layer&nbsp;2.
        </p>
        <div class="xh-actions">
          <a class="xh-btn" href="<?php echo esc_url(xclg_url('start')); ?>">Start here</a>
          <a class="xh-btn xh-btn-ghost" href="#mine">Start mining</a>
          <a class="xh-btn xh-btn-ghost" href="https://faucet.projectxcl.com/" target="_blank" rel="noopener">Claim free XCL</a>
        </div>
        <ul class="xh-chips">
          <li><b>Scrypt</b> PoW</li>
          <li><b>0%</b> pool fee</li>
          <li><b>No</b> dev fee</li>
          <li><b>Open</b> books</li>
        </ul>
      </div>

      <div class="xh-stack" aria-label="How the two layers connect">
        <div class="xh-layer xh-layer-l2">
          <div class="xh-layer-top">
            <span class="xh-tag">Layer 2</span>
            <span class="xh-live"><span class="xh-pulse"></span>Live</span>
          </div>
          <div class="xh-layer-name">ChaosSnail</div>
          <div class="xh-layer-meta">EVM &middot; Blockscout &middot; ~2s blocks</div>
          <div class="xh-layer-stat"><span>Latest block</span><b id="xhL2Block">&mdash;</b></div>
        </div>

        <div class="xh-link">
          <div class="xh-link-line"></div>
          <div class="xh-node">
            <img src="<?php echo $xh_logo_big; ?>" alt="XCL" width="88" height="88">
          </div>
          <div class="xh-link-label">
            <span>wXCL bridge &middot; 1:1</span>
            <b id="xhLiqMini">&mdash;</b>
          </div>
        </div>

        <div class="xh-layer xh-layer-l1">
          <div class="xh-layer-top">
            <span class="xh-tag">Layer 1</span>
            <span class="xh-live"><span class="xh-pulse"></span>Live</span>
          </div>
          <div class="xh-layer-name">Project Excelsior</div>
          <div class="xh-layer-meta">Proof-of-work &middot; native XCL</div>
          <div class="xh-layer-stat"><span>Block height</span><b id="xhL1Block">&mdash;</b></div>
        </div>
      </div>
    </div>

    <div class="xh-wrap">
      <div class="xh-stats">
        <div class="xh-stat"><span>Bridge liquidity</span><b id="xhStatLiq">&mdash;</b></div>
        <div class="xh-stat"><span>L2 block time</span><b id="xhStatTime">&mdash;</b></div>
        <div class="xh-stat"><span>L2 transactions</span><b id="xhStatTx">&mdash;</b></div>
        <div class="xh-stat"><span>L2 addresses</span><b id="xhStatAddr">&mdash;</b></div>
      </div>
    </div>
  </section>

  <!-- STORY -->
  <section class="xh-section xh-section-tight" id="story">
    <div class="xh-wrap">
      <div class="xh-head xh-story">
        <span class="xh-kicker">Our story</span>
        <h2>Excelsior means &ldquo;ever upward&rdquo;</h2>
        <p>Mining used to be something you could do from home. For most coins, it isn&rsquo;t anymore. XCL is our attempt to keep that door open.</p>
        <p>XCL started years ago as a small experiment. The first version had about ten people mining it, and it taught us what not to do. So we rebuilt it from the ground up on Litecoin Core: steady one-minute blocks, a difficulty algorithm that doesn&rsquo;t stall when big miners come and go, and no dev fee.</p>
        <p>For a long time, one person mined it, on one laptop.</p>
        <p>Then on December 8, 2026, something happened that no one planned. An ASIC miner nobody had invited found XCL on their own and pointed their machine at it. A week later we opened mining to everyone. Three days after that, a miner from our Discord made XCL&rsquo;s first trade on a decentralized exchange: a swap straight from one wallet to another, with no exchange in the middle.</p>
        <p>That&rsquo;s the whole idea. On the big scrypt coins, your home miner is a rounding error. <strong>On XCL, it&rsquo;s a real part of the network.</strong></p>
        <p>We publish exactly who holds what. The founder can&rsquo;t sell until mid-March 2027, and after that sales are capped and announced in advance. Rewards go to the people who show up early and keep the lights on.</p>
        <p class="xh-story-cta">If you&rsquo;ve got a scrypt miner gathering dust, or one that feels pointless on the big coins, come make it count.</p>
        <div class="xh-actions">
          <a class="xh-btn" href="#mine">Start mining</a>
          <a class="xh-btn xh-btn-ghost" href="#transparency">See who holds what</a>
        </div>
      </div>
    </div>
  </section>

  <!-- START HERE -->
  <section class="xh-section xh-section-tight" id="start">
    <div class="xh-wrap">
      <div class="xh-starthere">
        <div>
          <span class="xh-kicker">New to XCL?</span>
          <h2>Go from zero to your first XCL in five steps</h2>
          <p>A short guided path: what XCL is, which wallet to use, free XCL from the faucet, mining, and what you can do with it.</p>
        </div>
        <div class="xh-actions">
          <a class="xh-btn" href="<?php echo esc_url(xclg_url('start')); ?>">Start here</a>
          <a class="xh-btn xh-btn-ghost" href="<?php echo esc_url(xclg_url('learn')); ?>">Knowledge base</a>
        </div>
      </div>
    </div>
  </section>

  <!-- MINE -->
  <section class="xh-section" id="mine">
    <div class="xh-wrap">
      <div class="xh-head">
        <span class="xh-kicker">Mine XCL</span>
        <h2>Anyone can mine XCL</h2>
        <p>XCL is proof-of-work (scrypt), with a 50 XCL block reward every minute. Mine through the public pool, which charges no fee, through the independent Kobold Pool or Zalmex, or run your own node and mine solo.</p>
      </div>
      <div class="xh-grid">
        <a class="xh-card" href="https://pool.projectxcl.com/" target="_blank" rel="noopener">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><path d="M14 4l6 6M4 20l9-9M12 6l6 6-3 3-6-6z"/></svg></span>
          <span class="xh-card-tag">0% fee &middot; PPLNS</span>
          <h3>Public mining pool</h3>
          <p>Point a CPU, GPU or scrypt ASIC at the pool and get paid automatically. Use port 3333 for CPUs and GPUs, 3334 for ASICs.</p>
          <span class="xh-card-cta">Open pool &amp; setup guide &rarr;</span>
        </a>
        <a class="xh-card" href="https://koboldpool.com/xcl/" target="_blank" rel="noopener">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="6" r="2.5"/><circle cx="18" cy="18" r="2.5"/><path d="M8.3 11l7.4-4M8.3 13l7.4 4"/></svg></span>
          <span class="xh-card-tag">Independent &middot; 0% fee</span>
          <h3>Kobold Pool</h3>
          <p>A second XCL pool run by Kobold, not by Project XCL. PPLNS on xcl.koboldpool.com:4280, solo on port 4290, 5 XCL minimum payout. Any future fee is capped at 1% with 14 days' notice.</p>
          <span class="xh-card-cta">Open Kobold Pool &rarr;</span>
        </a>
        <a class="xh-card" href="https://zalmex.online/" target="_blank" rel="noopener">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="6" r="2.5"/><circle cx="18" cy="18" r="2.5"/><path d="M8.3 11l7.4-4M8.3 13l7.4 4"/></svg></span>
          <span class="xh-card-tag">Independent &middot; 0.5% fee</span>
          <h3>Zalmex</h3>
          <p>A multi-coin pool run by Zalmex, not by Project XCL. Use zalmex.online:3433 with your XCL address as the user and c=XCL as the password. Hourly payouts. Test with a small amount first.</p>
          <span class="xh-card-cta">Open Zalmex &rarr;</span>
        </a>
        <a class="xh-card" href="https://github.com/projectxcel/projectxcl/releases/latest" target="_blank" rel="noopener">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><path d="M12 3v12M7 10l5 5 5-5M4 19h16"/></svg></span>
          <span class="xh-card-tag">Core v0.21.7.3</span>
          <h3>Wallet &amp; node</h3>
          <p>Download XCL Core for Windows or Linux to hold XCL, run a full node and mine solo. New nodes find peers through seed.projectxcl.com.</p>
          <span class="xh-card-cta">Download XCL Core &rarr;</span>
        </a>
        <a class="xh-card" href="https://community.projectxcl.com/#programs" target="_blank" rel="noopener">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><path d="M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6L12 16.6 6.6 19.5l1.2-6L3.3 9.3l6.1-.7z"/></svg></span>
          <span class="xh-card-tag">+50% for 90 days</span>
          <h3>Early-miner bonus</h3>
          <p>Pool miners get an extra 50% of their weekly payouts from the community wallet, up to 2,000 XCL per address per week. It's paid every Tuesday.</p>
          <span class="xh-card-cta">See bonus details &rarr;</span>
        </a>
      </div>
      <div class="xh-code">
        <div class="xh-code-head"><span>Quick start (CPU)</span><button type="button" class="xh-copy" data-copy="xhMineCmd">Copy</button></div>
        <pre id="xhMineCmd">cpuminer -a scrypt -o stratum+tcp://pool.projectxcl.com:3333 -u YOUR_XCL_ADDRESS.rig1 -p x</pre>
      </div>
    </div>
  </section>

  <!-- USE XCL -->
  <section class="xh-section" id="use">
    <div class="xh-wrap">
      <div class="xh-head">
        <span class="xh-kicker">Use XCL</span>
        <h2>Send it, tip it, get paid in it</h2>
        <p>XCL tools that work today. Each one runs on the open XCL chain, and you can check every transaction in the explorer.</p>
      </div>
      <div class="xh-grid">
        <a class="xh-card" href="https://t.me/XCLTIPBOT" target="_blank" rel="noopener">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><path d="M21 4L3 11l6 2 2 6 3-4 5 4z"/><path d="M9 13l8-6"/></svg></span>
          <span class="xh-card-tag">Telegram &middot; @XCLTIPBOT</span>
          <h3>XCL tip bot</h3>
          <p>Deposit a little XCL, then tip anyone in a group chat with <code>/tip</code>. Withdraw to your own wallet any time.</p>
          <span class="xh-card-cta">Open @XCLTIPBOT &rarr;</span>
        </a>
        <a class="xh-card" href="https://pay.projectxcl.com/" target="_blank" rel="noopener">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="14" rx="3"/><path d="M3 10h18M7 15h4"/></svg></span>
          <span class="xh-card-tag">For sites &amp; sellers</span>
          <h3>Pay with XCL</h3>
          <p>Create an invoice with a QR code, get a signed webhook when it's paid, and receive the funds at your own address. Or host it yourself.</p>
          <span class="xh-card-cta">Accept XCL &rarr;</span>
        </a>
        <a class="xh-card" href="#bridge">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><path d="M4 9h13l-4-4M20 15H7l4 4"/></svg></span>
          <span class="xh-card-tag">wXCL &middot; 1:1</span>
          <h3>Bridge &amp; trade</h3>
          <p>Bridge XCL to wXCL on ChaosSnail to use it in contracts and swap on ChaosSwap. Every wXCL is backed by XCL held by the bridge.</p>
          <span class="xh-card-cta">Go to the bridge &rarr;</span>
        </a>
      </div>
    </div>
  </section>

  <!-- TRANSPARENCY -->
  <!-- MARKET (Gleec DEX) -->
  <section class="xh-section" id="market">
    <div class="xh-wrap">
      <div class="xh-head xh-head-row">
        <div>
          <span class="xh-kicker">Market</span>
          <h2>Trade XCL peer to peer</h2>
          <p>XCL trades on the Gleec DEX (formerly Komodo Wallet) through atomic swaps, wallet to wallet with no exchange in the middle. These are live order books and completed trades.</p>
        </div>
        <div class="xh-head-links">
          <a href="https://dex.gleec.com/" target="_blank" rel="noopener">Open the Gleec DEX &rarr;</a>
        </div>
      </div>
      <div class="xh-mkt">
        <div class="xh-mkt-stats">
          <div><span>Last trade</span><b id="xhMLast">&mdash;</b><small id="xhMLastSub"></small></div>
          <div><span>Best bid</span><b id="xhMBid">&mdash;</b><small id="xhMBidSub">buying XCL</small></div>
          <div><span>Best ask</span><b id="xhMAsk">&mdash;</b><small id="xhMAskSub">selling XCL</small></div>
        </div>
        <div class="xh-mkt-scroll">
          <table class="xh-mkt-table">
            <thead><tr><th>Time</th><th class="r">XCL</th><th class="r">Paid</th><th class="r">Price</th><th class="r xh-hide-sm">Tx</th></tr></thead>
            <tbody id="xhMTrades"><tr><td class="xh-mkt-empty" colspan="5">Loading market data&hellip;</td></tr></tbody>
          </table>
        </div>
        <div class="xh-mkt-cta">
          <a class="xh-btn" href="https://dex.gleec.com/" target="_blank" rel="noopener">Trade on Gleec DEX</a>
          <span class="xh-mkt-note" id="xhMNote">USD values use CoinGecko prices for the coin XCL was traded against. Not financial advice.</span>
        </div>
      </div>
      <p class="xh-fine" id="xhMUpdated"></p>
    </div>
  </section>

  <section class="xh-section" id="transparency">
    <div class="xh-wrap">
      <div class="xh-head xh-head-row">
        <div>
          <span class="xh-kicker">Transparency</span>
          <h2>Where every XCL is</h2>
          <p>Live from the chain. The founder's holdings, the bridge reserve and the community wallet are all published, along with every bonus and bounty payment.</p>
        </div>
        <div class="xh-head-links">
          <a href="https://community.projectxcl.com/" target="_blank" rel="noopener">Full transparency page &rarr;</a>
        </div>
      </div>
      <div class="xh-stats xh-stats-6">
        <div class="xh-stat"><span>Supply mined</span><b id="xhTSupply">&mdash;</b></div>
        <div class="xh-stat"><span>Block height</span><b id="xhTHeight">&mdash;</b></div>
        <div class="xh-stat"><span>Founder holds</span><b id="xhTFounder">&mdash;</b></div>
        <div class="xh-stat"><span>Community wallet</span><b id="xhTCommunity">&mdash;</b></div>
        <div class="xh-stat"><span>Bridge reserve</span><b id="xhTBridge">&mdash;</b></div>
        <div class="xh-stat"><span>wXCL backed</span><b id="xhTBacked">&mdash;</b></div>
      </div>
      <div class="xh-why">
        <div>
          <h3>100,000 XCL set aside for the community</h3>
          <p>The community wallet pays the early-miner bonus and bounties for real work, such as running nodes and pools, writing guides, translating, and finding bugs. Every payment shows up in the public ledger with its transaction.</p>
        </div>
        <div class="xh-actions" style="justify-content:flex-end">
          <a class="xh-btn" href="https://community.projectxcl.com/#bounties" target="_blank" rel="noopener">Open bounties</a>
          <a class="xh-btn xh-btn-ghost" href="https://community.projectxcl.com/#ledger" target="_blank" rel="noopener">Payment ledger</a>
        </div>
      </div>
      <p class="xh-fine" id="xhTUpdated"></p>
    </div>
  </section>

  <!-- SAFETY -->
  <section class="xh-section" id="safety">
    <div class="xh-wrap">
      <div class="xh-head">
        <span class="xh-kicker">Stay safe</span>
        <h2>Official links only</h2>
        <p>Scammers copy names and logos. Only the accounts below are official. Check any address before you send XCL to it.</p>
      </div>
      <div class="xh-safe">
        <div class="xh-safe-card">
          <h3>The only official accounts</h3>
          <table class="xh-safe-tbl">
            <tr><td>Websites</td><td>projectxcl.com and its subdomains (pool, faucet, community, pay, explorer), plus projectxcel.com, projectxcl.ai and chaossnail.com</td></tr>
            <tr><td>Telegram group</td><td><a href="https://t.me/projectxcl" target="_blank" rel="noopener"><b>t.me/projectxcl</b></a></td></tr>
        <tr><td>Discord server</td><td><a href="https://discord.gg/yc9zTTuB73" target="_blank" rel="noopener"><b>discord.gg/yc9zTTuB73</b></a></td></tr>
            <tr><td>Team on Telegram</td><td><a href="https://t.me/Projectxcldev" target="_blank" rel="noopener"><b>@Projectxcldev</b></a></td></tr>
            <tr><td>X (Twitter)</td><td><a href="https://x.com/ProjectXCL" target="_blank" rel="noopener"><b>@ProjectXCL</b></a></td></tr>
            <tr><td>Telegram tip bot</td><td><a href="https://t.me/XCLTIPBOT" target="_blank" rel="noopener"><b>@XCLTIPBOT</b></a></td></tr>
            <tr><td>Discord tip bot</td><td><b>XCL Tip Bot</b>, only inside the official Discord server</td></tr>
            <tr><td>Code &amp; downloads</td><td><a href="https://github.com/projectxcel" target="_blank" rel="noopener">github.com/projectxcel</a></td></tr>
          </table>
          <ul class="xh-safe-rules">
            <li>No one from XCL will ever message you first or ask for your seed words, private keys or passwords. Not even @Projectxcldev.</li>
            <li>There are no giveaways that require a deposit, and no support desk in DMs.</li>
          </ul>
        </div>
        <div class="xh-safe-card">
          <h3>Check an address</h3>
          <p>Paste an address someone gave you. If it belongs to an official XCL wallet (tip bot, faucet, pool, bridge or invoices), you'll see that here.</p>
          <form class="xh-check" id="xhVerify"><input id="xhVerifyIn" placeholder="xcl1&hellip;" autocomplete="off" spellcheck="false" aria-label="XCL address"><button class="xh-btn xh-btn-sm" type="submit">Check</button></form>
          <p class="xh-check-msg" id="xhVerifyMsg" role="status"></p>
        </div>
      </div>
    </div>
  </section>

  <!-- ECOSYSTEM -->
  <section class="xh-section" id="ecosystem">
    <div class="xh-wrap">
      <div class="xh-head">
        <span class="xh-kicker">Ecosystem</span>
        <h2>Everything you need, in one place</h2>
        <p>Mining, faucets, payments, explorers, name service, wallets and node software for XCL and ChaosSnail.</p>
      </div>
      <div class="xh-grid">
        <a class="xh-card" href="https://explorer.projectxcl.com/" target="_blank" rel="noopener">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><path d="M12 2l9 5v10l-9 5-9-5V7z"/><path d="M3 7l9 5 9-5M12 12v10"/></svg></span>
          <span class="xh-card-tag">XCL &middot; L1</span>
          <h3>XCL Explorer</h3>
          <p>Blocks, transactions and balances on the Project Excelsior base chain. Confirm deposits and withdrawals.</p>
          <span class="xh-card-cta">Open explorer &rarr;</span>
        </a>
        <a class="xh-card" href="https://explorer.chaossnail.com/" target="_blank" rel="noopener">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg></span>
          <span class="xh-card-tag">ChaosSnail &middot; L2</span>
          <h3>ChaosSnail Explorer</h3>
          <p>Track blocks, tokens and contracts on the L2 with Blockscout. Verify contracts when you're ready.</p>
          <span class="xh-card-cta">Open Blockscout &rarr;</span>
        </a>
        <a class="xh-card" href="https://faucet.chaossnail.com/" target="_blank" rel="noopener">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><path d="M12 3c3 4 6 7.2 6 10.5A6 6 0 016 13.5C6 10.2 9 7 12 3z"/></svg></span>
          <span class="xh-card-tag">Test gas</span>
          <h3>ChaosSnail Faucet</h3>
          <p>Grab test CHAOS to pay for gas, deploy and transact. Works great with MetaMask mobile.</p>
          <span class="xh-card-cta">Get funds &rarr;</span>
        </a>
        <a class="xh-card" href="https://projectxcl.com/?page_id=111">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><path d="M4 7h16M4 12h10M4 17h7"/><circle cx="18" cy="16" r="3"/></svg></span>
          <span class="xh-card-tag">.chaos names</span>
          <h3>ChaosSnail Name Service</h3>
          <p>Register human-readable .chaos names so you can send to a name instead of a long address.</p>
          <span class="xh-card-cta">Register a name &rarr;</span>
        </a>
        <a class="xh-card" href="https://projectxcl.com/?page_id=106">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><rect x="3" y="6" width="18" height="13" rx="3"/><path d="M3 10h18M16 14.5h2"/></svg></span>
          <span class="xh-card-tag">Wallet setup</span>
          <h3>Add ChaosSnail to MetaMask</h3>
          <p>A 30-second guide to connect MetaMask, Base Wallet or Trust Wallet on desktop and mobile.</p>
          <span class="xh-card-cta">View guide &rarr;</span>
        </a>
        <a class="xh-card" href="https://github.com/projectxcel/projectxcl/releases/latest" target="_blank" rel="noopener">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><path d="M8 9l-4 3 4 3M16 9l4 3-4 3M13.5 6l-3 12"/></svg></span>
          <span class="xh-card-tag">Core v0.21.7.3</span>
          <h3>XCL Wallets &amp; Node</h3>
          <p>Official XCL Core wallets for Windows and Linux, plus everything you need to run a node and mine.</p>
          <span class="xh-card-cta">Download &rarr;</span>
        </a>
        <a class="xh-card" href="https://faucet.projectxcl.com/" target="_blank" rel="noopener">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><path d="M12 3c3 4 6 7.2 6 10.5A6 6 0 016 13.5C6 10.2 9 7 12 3z"/></svg></span>
          <span class="xh-card-tag">XCL &middot; L1</span>
          <h3>XCL Faucet</h3>
          <p>Claim 2 free XCL every 24 hours to try the wallet, the tip bot and the bridge.</p>
          <span class="xh-card-cta">Claim XCL &rarr;</span>
        </a>
        <a class="xh-card" href="https://pool.projectxcl.com/" target="_blank" rel="noopener">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><path d="M14 4l6 6M4 20l9-9M12 6l6 6-3 3-6-6z"/></svg></span>
          <span class="xh-card-tag">Mining</span>
          <h3>XCL Mining Pool</h3>
          <p>Live pool hashrate, blocks found and your own payouts. No fee, with automatic payments.</p>
          <span class="xh-card-cta">Open pool &rarr;</span>
        </a>
        <a class="xh-card" href="https://community.projectxcl.com/" target="_blank" rel="noopener">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><circle cx="9" cy="8" r="3"/><circle cx="17" cy="9" r="2.5"/><path d="M3 19c0-3 3-5 6-5s6 2 6 5M15 15c3 0 6 1.5 6 4"/></svg></span>
          <span class="xh-card-tag">Open books</span>
          <h3>Community &amp; Bounties</h3>
          <p>Supply, reserves, the community wallet, bounties and the address checker, all in one place.</p>
          <span class="xh-card-cta">View &rarr;</span>
        </a>
        <a class="xh-card" href="https://pay.projectxcl.com/" target="_blank" rel="noopener">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="14" rx="3"/><path d="M3 10h18M7 15h4"/></svg></span>
          <span class="xh-card-tag">Payments</span>
          <h3>Pay with XCL</h3>
          <p>Invoices with QR codes and signed webhooks for any site or product that wants to accept XCL.</p>
          <span class="xh-card-cta">Open &rarr;</span>
        </a>
        <a class="xh-card" href="https://t.me/XCLTIPBOT" target="_blank" rel="noopener">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><path d="M21 4L3 11l6 2 2 6 3-4 5 4z"/><path d="M9 13l8-6"/></svg></span>
          <span class="xh-card-tag">Telegram</span>
          <h3>@XCLTIPBOT</h3>
          <p>Tip XCL in Telegram chats. Deposits and withdrawals go through the real XCL chain.</p>
          <span class="xh-card-cta">Open &rarr;</span>
        </a>
      </div>
    </div>
  </section>

  <!-- MARKETS (ChaosSwap) -->
  <section class="xh-section" id="markets">
    <div class="xh-wrap">
      <div class="xh-head xh-head-row">
        <div>
          <span class="xh-kicker">Markets</span>
          <h2>Trade wXCL on ChaosSwap</h2>
          <p>ChaosSwap is the decentralized exchange on ChaosSnail. Swap tokens priced in wXCL, or add liquidity and earn 0.3% of every trade in the pool.</p>
        </div>
        <div class="xh-head-links">
          <a href="https://dex.chaossnail.com/#stats" target="_blank" rel="noopener">All pools &rarr;</a>
          <a href="https://dex.chaossnail.com/api/pairs" target="_blank" rel="noopener">Price API &rarr;</a>
        </div>
      </div>
      <div class="xh-mkt">
        <div class="xh-mkt-stats">
          <div><span>Pools</span><b id="xhMktPools">&mdash;</b></div>
          <div><span>Liquidity</span><b id="xhMktTvl">&mdash;</b></div>
          <div><span>24h volume</span><b id="xhMktVol">&mdash;</b></div>
        </div>
        <div class="xh-mkt-scroll">
          <table class="xh-mkt-table">
            <thead><tr><th>Market</th><th class="r">Price</th><th class="r">24h</th><th class="r xh-hide-sm">Liquidity</th><th></th></tr></thead>
            <tbody id="xhMktRows"><tr><td colspan="5" class="xh-mkt-empty">Loading live markets&hellip;</td></tr></tbody>
          </table>
        </div>
        <div class="xh-mkt-cta">
          <a class="xh-btn" href="https://dex.chaossnail.com/" target="_blank" rel="noopener">Open ChaosSwap</a>
          <span class="xh-mkt-note">Live from the ChaosSnail chain &middot; prices in wXCL, which tracks XCL 1:1</span>
        </div>
      </div>
    </div>
  </section>
  <script>
  (function(){
    var API='https://dex.chaossnail.com/api/pairs', WXCL='0xe0bc89dd2236a8705cdb4d625961c498b0802af0', WCHAOS='0x7991e025b2d711b1da1c138d25358a1ae234009c';
    function esc(s){return String(s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
    function num(n){if(n==null||!isFinite(n))return '&mdash;';var a=Math.abs(n);if(a>=1e6)return (n/1e6).toFixed(2)+'M';if(a>=1e4)return (n/1e3).toFixed(1)+'K';if(a>=1)return n.toLocaleString(undefined,{maximumFractionDigits:2});if(a===0)return '0';return String(Number(n.toPrecision(4)));}
    function sym(t){return t.address===WCHAOS?'CHAOS':t.symbol;}
    function load(){
      fetch(API).then(function(r){return r.json();}).then(function(pairs){
        var live=pairs.filter(function(p){return (p.tvl_wxcl||0)>=0.01;});
        var tvl=0,vol=0;live.forEach(function(p){tvl+=p.tvl_wxcl||0;vol+=p.volume24h_wxcl||0;});
        document.getElementById('xhMktPools').textContent=live.length;
        document.getElementById('xhMktTvl').innerHTML=num(tvl)+' <small>wXCL</small>';
        document.getElementById('xhMktVol').innerHTML=num(vol)+' <small>wXCL</small>';
        var rows=live.map(function(p){
          var baseIs0=p.token1.address===WXCL||(p.token0.address!==WXCL&&p.token1.address===WCHAOS);
          var b=baseIs0?p.token0:p.token1,q=baseIs0?p.token1:p.token0;
          var price=baseIs0?p.price0:p.price1;
          var ch=baseIs0?p.change24h:(p.change24h>-100?100/(1+p.change24h/100)-100:0);
          var cls=ch>=0?'up':'down';
          return '<tr><td><b>'+esc(sym(b))+'</b> <span class="xh-mkt-q">/ '+esc(sym(q))+'</span></td><td class="r">'+num(price)+' <small>'+esc(sym(q))+'</small></td><td class="r '+cls+'">'+(ch>=0?'+':'')+ch.toFixed(2)+'%</td><td class="r xh-hide-sm">'+num(p.tvl_wxcl)+' <small>wXCL</small></td><td class="r"><a href="https://dex.chaossnail.com/" target="_blank" rel="noopener">Trade &rarr;</a></td></tr>';
        });
        document.getElementById('xhMktRows').innerHTML=rows.length?rows.join(''):'<tr><td colspan="5" class="xh-mkt-empty">No pools yet. Be the first to add liquidity on ChaosSwap.</td></tr>';
      }).catch(function(){document.getElementById('xhMktRows').innerHTML='<tr><td colspan="5" class="xh-mkt-empty">Live market data is unavailable right now.</td></tr>';});
    }
    load();setInterval(function(){if(!document.hidden)load();},30000);
  })();
  </script>

  <!-- HOW IT WORKS -->
  <section class="xh-section" id="how">
    <div class="xh-wrap">
      <div class="xh-head">
        <span class="xh-kicker">How it works</span>
        <h2>Two layers, one asset</h2>
        <p>XCL anchors value and history. ChaosSnail gives you EVM speed and familiar developer tooling.</p>
      </div>
      <ol class="xh-steps">
        <li><span class="xh-step-n">01</span><h3>Hold XCL</h3><p>Mine or acquire XCL on the Project Excelsior base chain.</p></li>
        <li><span class="xh-step-n">02</span><h3>Bridge in</h3><p>Send XCL to your bridge deposit address and receive wXCL 1:1 on ChaosSnail.</p></li>
        <li><span class="xh-step-n">03</span><h3>Build &amp; use</h3><p>Use wXCL in apps, swaps, NFTs and your own contracts on the L2.</p></li>
        <li><span class="xh-step-n">04</span><h3>Bridge out</h3><p>Burn wXCL whenever you like and withdraw XCL back to the base chain.</p></li>
      </ol>
      <div class="xh-why">
        <div>
          <h3>Why ChaosSnail exists</h3>
          <p>Because building should feel fast. ChaosSnail lets you deploy without friction and test new ideas in a familiar EVM environment, while staying tied to XCL value through the bridge.</p>
        </div>
        <ul class="xh-badges">
          <li>EVM-compatible</li><li>~2s blocks</li><li>MetaMask friendly</li><li>Blockscout explorer</li><li>wXCL bridge</li>
        </ul>
      </div>
    </div>
  </section>

  <!-- BRIDGE -->
  <section class="xh-section" id="bridge">
    <div class="xh-wrap">
      <div class="xh-head xh-head-row">
        <div>
          <span class="xh-kicker">Bridge</span>
          <h2>Bridge XCL &#8644; wXCL</h2>
          <p>Move value between Project Excelsior and ChaosSnail. Connect MetaMask to get your personal deposit address.</p>
        </div>
        <div class="xh-head-links">
          <a href="https://projectxcl.com/?page_id=86" target="_blank" rel="noopener">Full-page bridge &rarr;</a>
          <a href="https://explorer.chaossnail.com" target="_blank" rel="noopener">L2 explorer &rarr;</a>
        </div>
      </div>
      <div class="xh-bridge-grid">
        <div class="xh-bridge-embed">
          <?php echo do_shortcode('[chaos_snail_bridge]'); ?>
        </div>
        <aside class="xh-bridge-side">
          <div class="xh-liq" id="xclLiquidityCard">
            <div class="xh-liq-head">
              <span>Bridge liquidity</span>
              <span class="xh-liq-pill" id="xclLiquidityStatus">Loading&hellip;</span>
            </div>
            <div class="xh-liq-label">Available XCL</div>
            <div class="xh-liq-value" id="xclLiquidityTotal">&mdash;</div>
            <div class="xh-liq-sub" id="xclLiquiditySub">&mdash;</div>
            <div class="xh-liq-meta">
              <div><span>Method</span><b id="xclLiquidityMethod">&mdash;</b></div>
              <div><span>Updated</span><b id="xclLiquidityUpdated">&mdash;</b></div>
            </div>
          </div>
          <div class="xh-tips">
            <h3>Before you bridge</h3>
            <ul>
              <li>Send from a personal wallet you control, not an exchange.</li>
              <li>Need gas on the L2? Use the <a href="https://faucet.chaossnail.com/" target="_blank" rel="noopener">faucet</a>.</li>
              <li>New to ChaosSnail? <a href="https://projectxcl.com/?page_id=106">Add it to MetaMask</a> first.</li>
              <li>Read the <a href="https://projectxcl.com/?page_id=123">terms &amp; disclaimer</a>.</li>
            </ul>
          </div>
        </aside>
      </div>
    </div>
  </section>

  <!-- CTA -->
  <section class="xh-section">
    <div class="xh-wrap">
      <div class="xh-cta">
        <div>
          <h2>Mine it. Use it. Build with it.</h2>
          <p>Start mining on the 0% fee pool, claim free XCL from the faucet, or bridge to ChaosSnail and build. Everything is open, and you can check all of it on chain.</p>
        </div>
        <div class="xh-actions">
          <a class="xh-btn" href="https://pool.projectxcl.com/" target="_blank" rel="noopener">Start mining</a>
          <a class="xh-btn xh-btn-ghost" href="https://faucet.projectxcl.com/" target="_blank" rel="noopener">Claim free XCL</a>
        </div>
      </div>
    </div>
  </section>
</main>

<footer class="xh-footer">
  <div class="xh-wrap xh-footer-grid">
    <div class="xh-footer-brand">
      <a class="xh-brand" href="<?php echo esc_url(home_url('/')); ?>"><img src="<?php echo $xh_logo_small; ?>" alt="" width="30" height="30"><span class="xh-brand-text"><b>Project Excelsior</b><small>XCL &middot; ChaosSnail L2</small></span></a>
      <p>A proof-of-work base chain anyone can mine, and a fast EVM Layer 2, connected by a 1:1 bridge.</p>
      <p class="xh-social"><a href="https://t.me/projectxcl" target="_blank" rel="noopener">Telegram</a> &middot; <a href="https://discord.gg/yc9zTTuB73" target="_blank" rel="noopener">Discord</a> &middot; <a href="https://x.com/ProjectXCL" target="_blank" rel="noopener">X</a> &middot; <a href="https://github.com/projectxcel" target="_blank" rel="noopener">GitHub</a></p>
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
      <a href="https://github.com/projectxcel/projectxcl/releases/latest" target="_blank" rel="noopener">Download XCL Core</a>
    </div>
    <div>
      <h4>Use XCL</h4>
      <a href="https://t.me/XCLTIPBOT" target="_blank" rel="noopener">Tip bot (@XCLTIPBOT)</a>
      <a href="https://pay.projectxcl.com/" target="_blank" rel="noopener">Pay with XCL</a>
      <a href="#bridge">Bridge to wXCL</a>
      <a href="https://community.projectxcl.com/" target="_blank" rel="noopener">Transparency</a>
    </div>
    <div>
      <h4>Explore</h4>
      <a href="https://explorer.projectxcl.com/" target="_blank" rel="noopener">XCL Explorer</a>
      <a href="https://explorer.chaossnail.com" target="_blank" rel="noopener">ChaosSnail Explorer</a>
      <a href="https://projectxcl.com/?page_id=111">.chaos names</a>
      <a href="https://github.com/projectxcel" target="_blank" rel="noopener">GitHub</a>
      <a href="https://projectxcl.com/?page_id=123">Terms &amp; Disclaimer</a>
      <a href="https://projectxcl.com/?page_id=3">Privacy Policy</a>
      <a href="https://projectxcl.com/?page_id=211">Careers</a>
    </div>
  </div>
  <div class="xh-wrap xh-footer-bottom">
    <span>&copy; <span id="year"></span> MemeCoins, LLC. Project Excelsior and ChaosSnail are operated by MemeCoins, LLC. All rights reserved.</span>
    <a href="#top">Back to top &uarr;</a>
  </div>
</footer>

<script>
(function () {
  document.getElementById('year').textContent = new Date().getFullYear();

  // mobile menu
  var btn = document.querySelector('.xh-menu-btn'), menu = document.getElementById('xh-menu');
  btn.addEventListener('click', function () {
    var open = document.body.classList.toggle('xh-menu-open');
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
  menu.addEventListener('click', function (e) {
    if (e.target.tagName === 'A') { document.body.classList.remove('xh-menu-open'); btn.setAttribute('aria-expanded', 'false'); }
  });

  var $ = function (id) { return document.getElementById(id); };
  var fmt = function (n, d) {
    n = Number(n);
    if (!isFinite(n)) return '—';
    return n.toLocaleString(undefined, { maximumFractionDigits: d == null ? 8 : d });
  };
  var timeAgo = function (iso) {
    var t = new Date(iso).getTime();
    if (!isFinite(t)) return '—';
    var sec = Math.max(0, Math.floor((Date.now() - t) / 1000));
    if (sec < 10) return 'just now';
    if (sec < 60) return sec + 's ago';
    var min = Math.floor(sec / 60);
    if (min < 60) return min + 'm ago';
    return Math.floor(min / 60) + 'h ago';
  };

  // Bridge liquidity (same API and element IDs as before)
  var LIQ_API = 'https://bridgecall.projectxcl.com/v1/liquidity';
  function loadLiquidity() {
    var st = $('xclLiquidityStatus');
    fetch(LIQ_API).then(function (r) {
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return r.json();
    }).then(function (j) {
      if (!j || j.ok !== true) throw new Error('Bad response');
      $('xclLiquidityTotal').textContent = fmt(j.total) + ' XCL';
      $('xclLiquiditySub').textContent = 'Confirmed ' + fmt(j.confirmed) + ' · Unconfirmed ' + fmt(j.unconfirmed) + ' · Immature ' + fmt(j.immature);
      $('xclLiquidityMethod').textContent = j.method || '—';
      $('xclLiquidityUpdated').textContent = timeAgo(j.updatedAt);
      $('xclLiquidityUpdated').title = new Date(j.updatedAt).toLocaleString();
      st.textContent = 'Online'; st.className = 'xh-liq-pill xh-ok';
      $('xhStatLiq').textContent = fmt(j.total, 0) + ' XCL';
      $('xhLiqMini').textContent = fmt(j.total, 0) + ' XCL available';
    }).catch(function (e) {
      st.textContent = 'Offline'; st.className = 'xh-liq-pill xh-bad';
      $('xclLiquidityTotal').textContent = '—';
      $('xclLiquiditySub').textContent = 'Could not fetch bridge liquidity.';
      console.warn('Liquidity widget error:', e);
    });
  }

  // ChaosSnail L2 stats (Blockscout)
  function loadL2() {
    fetch('https://explorer.chaossnail.com/api/v2/stats').then(function (r) { return r.json(); }).then(function (s) {
      $('xhL2Block').textContent = '#' + fmt(s.total_blocks, 0);
      $('xhStatTx').textContent = fmt(s.total_transactions, 0);
      $('xhStatAddr').textContent = fmt(s.total_addresses, 0);
      if (s.average_block_time) $('xhStatTime').textContent = fmt(s.average_block_time / 1000, 1) + 's';
    }).catch(function () {});
  }

  // XCL L1 height (explorer)
  function loadL1() {
    fetch('https://explorer.projectxcl.com/ext/summary').then(function (r) { return r.json(); }).then(function (j) {
      var d = j && j.data && j.data[0];
      if (d && d.blockcount) $('xhL1Block').textContent = '#' + fmt(d.blockcount, 0);
    }).catch(function () { $('xhL1Block').textContent = 'View explorer'; });
  }


  // market (community.projectxcl.com/data/market.json)
  function loadMarket() {
    fetch('https://community.projectxcl.com/data/market.json', { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (m) {
      var usd = function (v) { return v == null ? '\u2014' : '$' + (v < 0.01 ? Number(v).toPrecision(3) : fmt(v, 4)); };
      var q = function (v) { return Number(v).toPrecision(4); };
      if (m.last) {
        $('xhMLast').textContent = usd(m.last.usd);
        $('xhMLastSub').textContent = q(m.last.price) + ' ' + m.last.quote + ' per XCL \u00b7 ' + timeAgo(m.last.time);
      } else { $('xhMLast').textContent = 'No trades yet'; }
      $('xhMBid').textContent = m.bestBidUsd == null ? 'None' : usd(m.bestBidUsd);
      $('xhMAsk').textContent = m.bestAskUsd == null ? 'None' : usd(m.bestAskUsd);
      if (m.bestBidUsd == null) $('xhMBidSub').textContent = 'post a buy order';
      if (m.bestAskUsd == null) $('xhMAskSub').textContent = 'post a sell order';
      var rows = (m.trades || []).slice(0, 8).map(function (t) {
        var tx = t.xclTx ? '<a href="https://explorer.projectxcl.com/tx/' + t.xclTx + '" target="_blank" rel="noopener">view</a>' : '';
        return '<tr><td>' + new Date(t.time).toLocaleDateString(undefined, { month: 'short', day: 'numeric' }) + ' <small>' + timeAgo(t.time) + '</small></td>' +
          '<td class="r">' + fmt(t.xcl, 0) + '</td><td class="r">' + q(t.quoteAmount) + ' <span class="xh-mkt-q">' + t.quote + '</span></td>' +
          '<td class="r">' + usd(t.usd) + '</td><td class="r xh-hide-sm">' + tx + '</td></tr>';
      });
      $('xhMTrades').innerHTML = rows.length ? rows.join('') : '<tr><td class="xh-mkt-empty" colspan="5">No trades yet. Be the first on the Gleec DEX.</td></tr>';
      $('xhMUpdated').textContent = 'Updated ' + timeAgo(m.updatedAt) + '. ' + (m.tradeCount || 0) + ' XCL trade' + (m.tradeCount === 1 ? '' : 's') + ' recorded.';
    }).catch(function () { $('xhMUpdated').textContent = 'Market data is temporarily unavailable. Check the Gleec DEX directly.'; });
  }
  loadMarket(); setInterval(loadMarket, 120000);

  // transparency (community.projectxcl.com/data/stats.json)
  function loadTransparency() {
    fetch('https://community.projectxcl.com/data/stats.json', { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (s) {
      var x = function (n) { return fmt(n, 0) + ' XCL'; };
      $('xhTSupply').textContent = x(s.chain.supply);
      $('xhTHeight').textContent = '#' + fmt(s.chain.height, 0);
      $('xhTFounder').textContent = x(s.founder.total);
      $('xhTCommunity').textContent = x(s.community.balance);
      $('xhTBridge').textContent = x(s.bridge.xcl);
      var pct = s.bridge.wxcl > 0 ? (s.bridge.xcl / s.bridge.wxcl) * 100 : 100;
      $('xhTBacked').textContent = (pct >= 100 ? '100' : pct.toFixed(2)) + '%';
      $('xhTUpdated').textContent = 'Updated ' + timeAgo(s.updatedAt) + ' from community.projectxcl.com.';
    }).catch(function () { $('xhTUpdated').textContent = 'Live numbers are on community.projectxcl.com.'; });
  }
  loadTransparency(); setInterval(loadTransparency, 60000);

  document.querySelectorAll('.xh-copy').forEach(function (b) {
    b.addEventListener('click', function () {
      var el = $(b.getAttribute('data-copy'));
      if (navigator.clipboard) navigator.clipboard.writeText(el.textContent).then(function () { b.textContent = 'Copied'; setTimeout(function () { b.textContent = 'Copy'; }, 1500); });
    });
  });

  $('xhVerify').addEventListener('submit', function (e) {
    e.preventDefault();
    var a = $('xhVerifyIn').value.trim(), m = $('xhVerifyMsg');
    if (!a) return;
    m.className = 'xh-check-msg'; m.textContent = 'Checking…';
    fetch('https://pay.projectxcl.com/api/verify/' + encodeURIComponent(a), { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (r) {
      if (!r.valid) { m.className = 'xh-check-msg err'; m.textContent = 'That is not a valid XCL address.'; }
      else if (r.official) { m.className = 'xh-check-msg ok'; m.textContent = 'Official: ' + r.owner + '.'; }
      else { m.className = 'xh-check-msg warn'; m.textContent = 'Not an official XCL wallet. That is normal for a person\'s own address, but if someone claimed it belongs to the tip bot, faucet, pool or bridge, it is a scam.'; }
    }).catch(function () { m.className = 'xh-check-msg err'; m.textContent = 'Could not check right now. Try again.'; });
  });

  loadLiquidity(); loadL2(); loadL1();
  setInterval(loadLiquidity, 10000);
  setInterval(loadL2, 15000);
  setInterval(loadL1, 60000);
})();
</script>

<?php wp_footer(); ?>
</body>
</html>
