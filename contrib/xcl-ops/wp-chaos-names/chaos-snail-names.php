<?php
/*
Plugin Name: ChaosSnail Name Service UI
Description: Search, register, renew and point .chaos names on ChaosSnail. Use the [chaos_snail_name_service] shortcode.
Version: 1.1.1
Author: Project Excelsior Dev
*/

if (!defined('ABSPATH')) exit;

class ChaosSnail_NameService_UI {
  const VERSION = '1.1.1';

  // ---- UPDATE THESE IF YOU REDEPLOY ----
  private $RPC_URL         = 'https://rpc.chaossnail.com';
  private $CHAIN_ID        = 13371337;
  private $NAMESERVICE     = '0x24dc4F0e4a47ec74242D80A65fA502fcf9C534e6';
  private $RESOLVER        = '0x1fB0D15C9838Fb7dE280608A20483cAA45254b98';
  private $NAMES_NFT       = '0xE30a4841C4FbacB5a65a05A15e80D5b4207B8003';
  private $BLOCKSCOUT_BASE = 'https://explorer.chaossnail.com';

  public function __construct() {
    add_shortcode('chaos_snail_name_service', [$this, 'render_shortcode']);
    add_action('wp_enqueue_scripts', [$this, 'enqueue_assets']);
  }

  public function enqueue_assets() {
    if (!is_singular()) return;
    global $post;
    if (!$post || !has_shortcode($post->post_content, 'chaos_snail_name_service')) return;

    $url = plugin_dir_url(__FILE__);
    wp_enqueue_style('csn-names-css', $url . 'assets/names.css', [], self::VERSION);
    wp_enqueue_script('ethers-v5', 'https://cdn.jsdelivr.net/npm/ethers@5.7.2/dist/ethers.umd.min.js', [], '5.7.2', true);
    wp_enqueue_script('csn-names-js', $url . 'assets/names.js', ['ethers-v5'], self::VERSION, true);

    $bridge = get_posts(['name' => 'bridge', 'post_type' => 'page', 'post_status' => 'publish', 'numberposts' => 1]);
    $metamask = get_posts(['name' => 'add-to-metamask', 'post_type' => 'page', 'post_status' => 'publish', 'numberposts' => 1]);

    wp_localize_script('csn-names-js', 'CSN_NAMES_CONFIG', [
      'rpcUrl'      => $this->RPC_URL,
      'chainId'     => $this->CHAIN_ID,
      'nameService' => $this->NAMESERVICE,
      'resolver'    => $this->RESOLVER,
      'namesNft'    => $this->NAMES_NFT,
      'blockscout'  => $this->BLOCKSCOUT_BASE,
      'bridgeUrl'   => $bridge ? get_permalink($bridge[0]) : home_url('/'),
      'metamaskUrl' => $metamask ? get_permalink($metamask[0]) : home_url('/'),
      'faucetUrl'   => 'https://faucet.chaossnail.com',
    ]);
  }

  public function render_shortcode() {
    ob_start(); ?>
<div class="csn" id="csnApp">
  <p class="csn-lead">A <b>.chaos</b> name is a short, readable name like <code>yourname.chaos</code> that points to your ChaosSnail wallet. Each name is an NFT you own, paid for a year at a time in wXCL.</p>

  <div class="csn-wallet" id="csnWalletBar">
    <div class="csn-wallet-info">
      <span class="csn-dot" id="csnDot"></span>
      <div>
        <div class="csn-wallet-title" id="csnWalletTitle">Wallet not connected</div>
        <div class="csn-wallet-sub" id="csnWalletSub">You can search names without connecting. Connect MetaMask to register one.</div>
      </div>
    </div>
    <div class="csn-wallet-actions">
      <button type="button" class="csn-btn" id="csnConnectBtn">Connect wallet</button>
      <button type="button" class="csn-btn" id="csnSwitchBtn" hidden>Switch to ChaosSnail</button>
    </div>
  </div>

  <section class="csn-card">
    <h2 class="csn-h">Find a name</h2>
    <form class="csn-search" id="csnSearchForm" autocomplete="off">
      <div class="csn-input-wrap">
        <input id="csnName" class="csn-input" placeholder="yourname" maxlength="40" spellcheck="false" aria-label="Name to search">
        <span class="csn-suffix">.chaos</span>
      </div>
      <button type="submit" class="csn-btn">Search</button>
    </form>
    <p class="csn-hint">3 to 32 characters: lowercase letters, numbers and dashes. It can't start or end with a dash.</p>
    <div class="csn-result" id="csnResult" hidden></div>
  </section>

  <section class="csn-card" id="csnMineCard" hidden>
    <div class="csn-card-head">
      <h2 class="csn-h">Your names</h2>
      <button type="button" class="csn-link-btn" id="csnRefreshBtn">Refresh</button>
    </div>
    <div id="csnMine"></div>
  </section>

  <div class="csn-status" id="csnStatus" role="status" aria-live="polite" hidden></div>

  <section class="csn-card">
    <h2 class="csn-h">Prices</h2>
    <p class="csn-muted">Shorter names cost more. The price is per year, paid in wXCL, and renewing costs the same.</p>
    <table class="csn-table">
      <thead><tr><th>Name length</th><th>Price per year</th><th>Example</th></tr></thead>
      <tbody id="csnPrices">
        <tr><td>3 characters</td><td data-len="3">…</td><td>xcl.chaos</td></tr>
        <tr><td>4 characters</td><td data-len="4">…</td><td>mine.chaos</td></tr>
        <tr><td>5 characters</td><td data-len="5">…</td><td>snail.chaos</td></tr>
        <tr><td>6 characters</td><td data-len="6">…</td><td>miners.chaos</td></tr>
        <tr><td>7 or more</td><td data-len="7">…</td><td>satoshi.chaos</td></tr>
      </tbody>
    </table>
  </section>

  <section class="csn-card">
    <h2 class="csn-h">Look up a name</h2>
    <p class="csn-muted">See which wallet a .chaos name points to before you send anything to it.</p>
    <form class="csn-search" id="csnLookupForm" autocomplete="off">
      <div class="csn-input-wrap">
        <input id="csnLookup" class="csn-input" placeholder="name" maxlength="40" spellcheck="false" aria-label="Name to look up">
        <span class="csn-suffix">.chaos</span>
      </div>
      <button type="submit" class="csn-btn csn-btn-ghost">Look up</button>
    </form>
    <div class="csn-result" id="csnLookupOut" hidden></div>
  </section>

  <section class="csn-card">
    <h2 class="csn-h">What you need</h2>
    <ul class="csn-list">
      <li><b>MetaMask on ChaosSnail.</b> The Connect button adds the network for you, or follow <a href="<?php echo esc_url(get_permalink(get_page_by_path('add-to-metamask'))); ?>">Add ChaosSnail to MetaMask</a>.</li>
      <li><b>wXCL to pay for the name.</b> Bridge XCL to get it: <a href="<?php echo esc_url(get_permalink(get_page_by_path('bridge'))); ?>">Bridge XCL to ChaosSnail</a>.</li>
      <li><b>A little CHAOS for gas.</b> It's free from <a href="https://faucet.chaossnail.com" target="_blank" rel="noopener">faucet.chaossnail.com</a>.</li>
    </ul>
    <p class="csn-muted">The first registration takes two wallet confirmations: one to let the name service take the exact wXCL price, and one to register. When a name expires, it has a short grace period in which only its owner can renew it.</p>
    <p class="csn-muted">Name fees are burned: the wXCL goes to the dead address <span class="csn-mono">0x…dEaD</span>, where no one can spend it. The burned total is shown on the <a href="https://community.projectxcl.com/" target="_blank" rel="noopener">transparency page</a>.</p>
    <p class="csn-muted">Contracts: name service <a class="csn-mono" href="<?php echo esc_url($this->BLOCKSCOUT_BASE . '/address/' . $this->NAMESERVICE); ?>" target="_blank" rel="noopener"><?php echo esc_html(substr($this->NAMESERVICE, 0, 8) . '…' . substr($this->NAMESERVICE, -4)); ?></a> · resolver <a class="csn-mono" href="<?php echo esc_url($this->BLOCKSCOUT_BASE . '/address/' . $this->RESOLVER); ?>" target="_blank" rel="noopener"><?php echo esc_html(substr($this->RESOLVER, 0, 8) . '…' . substr($this->RESOLVER, -4)); ?></a> · names NFT <a class="csn-mono" href="<?php echo esc_url($this->BLOCKSCOUT_BASE . '/token/' . $this->NAMES_NFT); ?>" target="_blank" rel="noopener"><?php echo esc_html(substr($this->NAMES_NFT, 0, 8) . '…' . substr($this->NAMES_NFT, -4)); ?></a></p>
  </section>
</div>
    <?php
    return ob_get_clean();
  }
}

new ChaosSnail_NameService_UI();
