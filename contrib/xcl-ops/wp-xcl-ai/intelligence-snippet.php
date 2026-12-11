/**
 * XCL Intelligence REST endpoint (read-only, WPCode PHP snippet on projectxcl.ai)
 * POST /wp-json/xcl/v1/intelligence  {"kind": "network"|"tx"|"block"|"ask", "input": "..."}
 *
 * Plain-language explanations built from public data:
 *  - XCL explorer API (explorer.projectxcl.com) for blocks and transactions
 *  - community.projectxcl.com/data/stats.json to name the pool, community wallet and bridge reserve
 *  - the projectxcl.com guides (WordPress REST) for "Ask XCL"
 * No AI model, no API keys, no wallets, no private data.
 */

if (!defined('XCL_INTEL_EXPLORER')) define('XCL_INTEL_EXPLORER', 'https://explorer.projectxcl.com');

add_action('rest_api_init', function () {
  register_rest_route('xcl/v1', '/intelligence', [
    'methods'  => 'POST',
    'callback' => 'xcl_intel_handler',
    'permission_callback' => '__return_true', // public, read-only
  ]);
});

function xcl_intel_handler(WP_REST_Request $request) {
  // Simple per-visitor limit: 30 requests per 10 minutes.
  $ip = isset($_SERVER['REMOTE_ADDR']) ? $_SERVER['REMOTE_ADDR'] : 'x';
  $rk = 'xcli_rl_' . md5($ip);
  $n = intval(get_transient($rk));
  if ($n >= 30) return ['ok' => false, 'error' => 'Too many requests. Please wait a few minutes.'];
  set_transient($rk, $n + 1, 600);

  $p = $request->get_json_params();
  $kind = isset($p['kind']) ? strtolower(trim((string) $p['kind'])) : '';
  $input = isset($p['input']) ? trim((string) $p['input']) : '';
  if (strlen($input) > 1500) $input = substr($input, 0, 1500);

  try {
    switch ($kind) {
      case 'network': $r = xcl_intel_network(); break;
      case 'tx':      $r = xcl_intel_tx($input); break;
      case 'block':   $r = xcl_intel_block($input); break;
      case 'ask':     $r = xcl_intel_ask($input); break;
      default: return ['ok' => false, 'error' => 'Unknown request type.'];
    }
  } catch (Throwable $e) {
    return ['ok' => false, 'error' => 'Something went wrong. Please try again.'];
  }
  if (isset($r['error'])) return ['ok' => false, 'error' => $r['error']];
  return ['ok' => true, 'result' => $r];
}

/* ---------- helpers ---------- */

function xcl_intel_get($url, $ttl = 0) {
  $key = 'xcli_' . md5($url);
  if ($ttl) { $c = get_transient($key); if ($c !== false) return $c; }
  $resp = wp_remote_get($url, ['timeout' => 8, 'headers' => ['Accept' => 'application/json']]);
  if (is_wp_error($resp) || wp_remote_retrieve_response_code($resp) != 200) return null;
  $j = json_decode(wp_remote_retrieve_body($resp), true);
  if ($ttl && $j !== null) set_transient($key, $j, $ttl);
  return $j;
}

function xcl_intel_amt($sats) {
  $s = number_format($sats / 1e8, 8, '.', ',');
  $s = rtrim(rtrim($s, '0'), '.');
  return $s . ' XCL';
}

function xcl_intel_ago($ts) {
  $d = time() - intval($ts);
  if ($d < 0) $d = 0;
  if ($d < 90) return 'about a minute ago';
  if ($d < 5400) return round($d / 60) . ' minutes ago';
  if ($d < 172800) return round($d / 3600) . ' hours ago';
  return round($d / 86400) . ' days ago';
}

function xcl_intel_dur($sec) {
  $sec = max(0, intval($sec));
  if ($sec < 120) return $sec . ' seconds';
  if ($sec < 7200) return round($sec / 60) . ' minutes';
  return round($sec / 3600, 1) . ' hours';
}

function xcl_intel_hash($hps) {
  $u = ['H/s', 'KH/s', 'MH/s', 'GH/s', 'TH/s', 'PH/s'];
  $i = 0; $v = floatval($hps);
  while ($v >= 1000 && $i < count($u) - 1) { $v /= 1000; $i++; }
  return number_format($v, 2) . ' ' . $u[$i];
}

function xcl_intel_short($a) {
  $a = (string) $a;
  return strlen($a) > 20 ? substr($a, 0, 10) . '…' . substr($a, -6) : $a;
}

function xcl_intel_labels() {
  $l = get_transient('xcli_labels');
  if ($l !== false) return $l;
  $l = [];
  $s = xcl_intel_get('https://community.projectxcl.com/data/stats.json');
  if (is_array($s)) {
    if (!empty($s['pool']['address'])) $l[$s['pool']['address']] = 'the XCL mining pool';
    if (!empty($s['community']['address'])) $l[$s['community']['address']] = 'the community wallet';
    if (!empty($s['bridge']['addresses']) && is_array($s['bridge']['addresses'])) {
      foreach ($s['bridge']['addresses'] as $a) $l[$a] = 'the bridge reserve';
    }
  }
  set_transient('xcli_labels', $l, 1800);
  return $l;
}

function xcl_intel_who($addr, $labels) {
  return isset($labels[$addr]) ? xcl_intel_short($addr) . ' (' . $labels[$addr] . ')' : xcl_intel_short($addr);
}

/* ---------- network ---------- */

function xcl_intel_network() {
  $snap = function_exists('xcl_ai_snapshot_handler') ? xcl_ai_snapshot_handler(new WP_REST_Request('GET')) : [];
  $h = isset($snap['latest_block']) ? $snap['latest_block'] : xcl_intel_get(XCL_INTEL_EXPLORER . '/api/getblockcount', 30);
  if (!$h) return ['error' => 'The XCL network data is unavailable right now. Please try again shortly.'];
  $avg = isset($snap['avg_block_time_sec']) ? $snap['avg_block_time_sec'] : null;
  $mp = isset($snap['mempool']) ? $snap['mempool'] : null;
  $diff = xcl_intel_get(XCL_INTEL_EXPLORER . '/api/getdifficulty', 60);
  $hps = xcl_intel_get(XCL_INTEL_EXPLORER . '/api/getnetworkhashps', 60);

  $s = 'The XCL network is online at block ' . number_format($h) . '.';
  if ($avg) {
    $pace = $avg <= 75 ? 'close to the 60-second target' : ($avg <= 150 ? 'a little slower than the 60-second target' : 'slower than the 60-second target');
    $s .= ' Blocks are arriving every ' . $avg . ' seconds on average, ' . $pace . '.';
  }
  if ($mp !== null) $s .= ' ' . ($mp == 0 ? 'No transactions are waiting' : ($mp == 1 ? '1 transaction is waiting' : $mp . ' transactions are waiting')) . ' to be mined.';
  if ($hps) $s .= ' Network hashrate is about ' . xcl_intel_hash($hps) . '.';
  if ($diff) $s .= ' Difficulty is ' . round(floatval($diff), 4) . ' and adjusts every block.';
  if ($avg && $avg > 150) $s .= ' If a block ever takes more than 30 minutes, stall protection lowers difficulty so the chain keeps moving.';

  return [
    'summary' => $s,
    'details' => [
      'latest_block' => intval($h),
      'avg_block_time_sec' => $avg,
      'mempool' => $mp,
      'hashrate' => $hps ? xcl_intel_hash($hps) : null,
      'difficulty' => $diff ? round(floatval($diff), 6) : null,
    ],
  ];
}

/* ---------- transaction ---------- */

function xcl_intel_tx($txid) {
  $txid = strtolower(trim($txid));
  if (!preg_match('/^[a-f0-9]{64}$/', $txid)) return ['error' => 'Please paste a valid 64-character transaction ID.'];
  $g = xcl_intel_get(XCL_INTEL_EXPLORER . '/ext/gettx/' . $txid);
  if (!is_array($g) || empty($g['tx'])) {
    return ['error' => 'That transaction was not found on the XCL explorer. It may still be unconfirmed, or it may belong to a different blockchain.'];
  }
  $tx = $g['tx'];
  $count = intval(xcl_intel_get(XCL_INTEL_EXPLORER . '/api/getblockcount', 15));
  $height = intval($tx['blockindex']);
  $conf = $count ? max(0, $count - $height + 1) : null;
  $labels = xcl_intel_labels();
  $vin = isset($tx['vin']) ? $tx['vin'] : [];
  $vout = isset($tx['vout']) ? $tx['vout'] : [];
  $coinbase = !empty($vin) && isset($vin[0]['addresses']) && $vin[0]['addresses'] === 'coinbase';

  $in = 0; foreach ($vin as $v) $in += intval($v['amount']);
  $out = 0; foreach ($vout as $v) $out += intval($v['amount']);
  $fee = $coinbase ? 0 : max(0, $in - $out);

  $lines = [];
  $flags = [];
  $follow = [];
  if ($coinbase) {
    $to = [];
    foreach ($vout as $v) if (intval($v['amount']) > 0) $to[] = xcl_intel_who($v['addresses'], $labels);
    $lines[] = 'This is a block reward (coinbase) transaction. It created ' . xcl_intel_amt($out) . ' in block ' . number_format($height) . ', mined ' . xcl_intel_ago($tx['timestamp']) . ', and paid it to ' . implode(', ', $to) . '.';
    if ($conf !== null) {
      $lines[] = $conf >= 100
        ? 'It has ' . number_format($conf) . ' confirmations, so the coins are mature and can be spent.'
        : 'It has ' . $conf . ' confirmations. Newly mined coins can be spent after 100, so ' . (100 - $conf) . ' more are needed.';
    }
  } else {
    $lines[] = 'This transaction moved ' . xcl_intel_amt($out) . ' from ' . count($vin) . ' input' . (count($vin) == 1 ? '' : 's') . ' to ' . count($vout) . ' output' . (count($vout) == 1 ? '' : 's') . '. It was included in block ' . number_format($height) . ', ' . xcl_intel_ago($tx['timestamp']) . ', with a fee of ' . xcl_intel_amt($fee) . '.';
    $parts = [];
    foreach (array_slice($vout, 0, 4) as $v) $parts[] = xcl_intel_who($v['addresses'], $labels) . ' received ' . xcl_intel_amt($v['amount']);
    if ($parts) $lines[] = 'Outputs: ' . implode('; ', $parts) . (count($vout) > 4 ? '; and ' . (count($vout) - 4) . ' more.' : '.');

    $fromLabels = []; foreach ($vin as $v) if (isset($labels[$v['addresses']])) $fromLabels[$labels[$v['addresses']]] = true;
    $toLabels = []; foreach ($vout as $v) if (isset($labels[$v['addresses']])) $toLabels[$labels[$v['addresses']]] = true;
    if (isset($toLabels['the bridge reserve']) && !isset($fromLabels['the bridge reserve'])) {
      $lines[] = 'One output goes to the bridge reserve, so this looks like a bridge deposit. The bridge mints the same amount of wXCL on ChaosSnail once the deposit has enough confirmations (10 for up to 100 XCL, more for larger amounts).';
    } elseif (isset($fromLabels['the bridge reserve'])) {
      $lines[] = 'The coins came from the bridge reserve, so this looks like XCL released after someone burned wXCL on ChaosSnail.';
    } elseif (isset($fromLabels['the XCL mining pool'])) {
      $lines[] = 'The coins came from the mining pool, so this is a pool payout to miners.';
    } elseif (isset($fromLabels['the community wallet'])) {
      $lines[] = 'The coins came from the community wallet, so this is a community payment (for example a miner bonus, bounty or faucet top-up). These appear in the public ledger at community.projectxcl.com.';
    }
    if ($conf !== null) {
      $lines[] = $conf >= 6
        ? 'It has ' . number_format($conf) . ' confirmations, which is considered settled for normal amounts.'
        : 'It has ' . $conf . ' confirmation' . ($conf == 1 ? '' : 's') . '. Wait for at least 6 before treating it as final.';
    }
    if ($fee > 10000000) $flags[] = 'The fee (' . xcl_intel_amt($fee) . ') is higher than usual for XCL.';
  }
  if ($conf !== null && $conf < 6) $flags[] = 'Few confirmations so far.';
  $follow[] = 'View it on the explorer: ' . XCL_INTEL_EXPLORER . '/tx/' . $txid;

  return [
    'summary' => implode(' ', $lines),
    'details' => ['_tx_facts' => [
      'txid' => xcl_intel_short($txid),
      'type' => $coinbase ? 'block reward' : 'transfer',
      'block_height' => $height,
      'blockhash' => isset($tx['blockhash']) ? $tx['blockhash'] : null,
      'confirmations' => $conf,
      'total_output' => xcl_intel_amt($out),
      'fee' => $coinbase ? null : rtrim(rtrim(number_format($fee / 1e8, 8, '.', ''), '0'), '.'),
      'inputs' => count($vin),
      'outputs' => count($vout),
    ]],
    'risk_flags' => $flags,
    'follow_ups' => $follow,
  ];
}

/* ---------- block ---------- */

function xcl_intel_block($v) {
  $v = trim($v);
  if (preg_match('/^[0-9]+$/', $v)) {
    $hash = xcl_intel_get(XCL_INTEL_EXPLORER . '/api/getblockhash?index=' . intval($v));
  } elseif (preg_match('/^[a-fA-F0-9]{64}$/', $v)) {
    $hash = strtolower($v);
  } else {
    return ['error' => 'Please enter a block hash or block height.'];
  }
  if (!is_string($hash) || !preg_match('/^[a-f0-9]{64}$/', $hash)) return ['error' => 'That block was not found. The XCL chain may not have reached that height yet.'];
  $b = xcl_intel_get(XCL_INTEL_EXPLORER . '/api/getblock?hash=' . $hash);
  if (!is_array($b) || !isset($b['height'])) return ['error' => 'That block was not found on the XCL explorer.'];

  $labels = xcl_intel_labels();
  $ntx = isset($b['tx']) && is_array($b['tx']) ? count($b['tx']) : 0;
  $gap = null;
  if (!empty($b['previousblockhash'])) {
    $prev = xcl_intel_get(XCL_INTEL_EXPLORER . '/api/getblock?hash=' . $b['previousblockhash'], 3600);
    if (is_array($prev) && isset($prev['time'])) $gap = intval($b['time']) - intval($prev['time']);
  }
  $winner = null; $reward = null;
  if ($ntx) {
    $cb = xcl_intel_get(XCL_INTEL_EXPLORER . '/ext/gettx/' . $b['tx'][0], 3600);
    if (is_array($cb) && !empty($cb['tx']['vout'])) {
      $reward = 0; $to = [];
      foreach ($cb['tx']['vout'] as $o) { $reward += intval($o['amount']); if (intval($o['amount']) > 0) $to[] = xcl_intel_who($o['addresses'], $labels); }
      $winner = implode(', ', $to);
    }
  }

  $s = 'Block ' . number_format($b['height']) . ' was mined ' . xcl_intel_ago($b['time']) . ' (' . gmdate('M j, Y H:i', intval($b['time'])) . ' UTC).';
  $s .= ' It holds ' . $ntx . ' transaction' . ($ntx == 1 ? '' : 's') . ($ntx == 1 ? ', just the block reward' : '') . ', is ' . number_format(intval($b['size'])) . ' bytes, and has ' . number_format(intval($b['confirmations'])) . ' confirmation' . (intval($b['confirmations']) == 1 ? '' : 's') . '.';
  if ($winner) $s .= ' The block reward of ' . xcl_intel_amt($reward) . ' went to ' . $winner . '.';
  if ($gap !== null) {
    $s .= ' It arrived ' . xcl_intel_dur($gap) . ' after the previous block (target: 60 seconds).';
    if ($gap > 1800) $s .= ' Because that gap was over 30 minutes, stall protection made this block easier to mine.';
  }
  $s .= ' Difficulty was ' . round(floatval($b['difficulty']), 4) . '.';

  return [
    'summary' => $s,
    'details' => ['_block_facts' => [
      'height' => intval($b['height']),
      'hash' => xcl_intel_short($hash),
      'tx_count' => $ntx,
      'confirmations' => intval($b['confirmations']),
      'size_bytes' => intval($b['size']),
      'difficulty' => round(floatval($b['difficulty']), 6),
      'seconds_after_previous' => $gap,
      'time_utc' => gmdate('Y-m-d H:i', intval($b['time'])),
    ]],
    'follow_ups' => ['View it on the explorer: ' . XCL_INTEL_EXPLORER . '/block/' . $hash],
  ];
}

/* ---------- ask ---------- */

function xcl_intel_sections() {
  $c = get_transient('xcli_guides');
  if ($c !== false) return $c;
  $slugs = 'start,learn,what-is-xcl,wallets,addresses-and-confirmations,xcl-faucet,mining-pool,solo-mining,bounties,tip-bot,pay-with-xcl,bridge,add-to-metamask,staying-safe,network-facts,faq,chaos-snail-name-service';
  $pages = xcl_intel_get('https://projectxcl.com/?rest_route=/wp/v2/pages&slug=' . $slugs . '&per_page=50&_fields=slug,title,link,content');
  $out = [];
  if (is_array($pages)) {
    foreach ($pages as $p) {
      $title = html_entity_decode(wp_strip_all_tags($p['title']['rendered']), ENT_QUOTES);
      $html = $p['content']['rendered'];
      $parts = preg_split('/<h2[^>]*>(.*?)<\/h2>/is', $html, -1, PREG_SPLIT_DELIM_CAPTURE);
      $head = $title;
      for ($i = 0; $i < count($parts); $i++) {
        if ($i % 2 == 1) { $head = html_entity_decode(wp_strip_all_tags($parts[$i]), ENT_QUOTES); continue; }
        $text = trim(preg_replace('/\s+/', ' ', html_entity_decode(wp_strip_all_tags($parts[$i]), ENT_QUOTES)));
        if (strlen($text) < 40) continue;
        $out[] = ['page' => $title, 'head' => $head, 'text' => $text, 'link' => $p['link']];
      }
    }
  }
  if ($out) set_transient('xcli_guides', $out, 3600);
  return $out;
}

function xcl_intel_words($s) {
  $stop = array_flip(explode(',', 'a,an,the,is,are,was,were,be,to,of,and,or,in,on,for,with,how,what,why,when,where,who,which,do,does,did,i,me,my,you,your,it,its,can,could,should,would,will,there,this,that,these,those,about,from,as,at,by,if,then,than,so,any,some,get,need,much,many,does,xcl,please,tell,explain'));
  preg_match_all('/[a-z0-9]+/', strtolower($s), $m);
  $w = [];
  foreach ($m[0] as $t) { if (strlen($t) < 2 || isset($stop[$t])) continue; $w[] = $t; }
  return array_values(array_unique($w));
}

function xcl_intel_ask($q) {
  $pos = stripos($q, 'Question:');
  if ($pos !== false) $q = trim(substr($q, $pos + 9));
  if (strlen($q) < 3) return ['error' => 'Please enter a complete question.'];
  $words = xcl_intel_words($q);
  $secs = xcl_intel_sections();
  if (!$secs) return ['error' => 'The XCL guides are unavailable right now. Please try again shortly.'];

  $best = null; $bestScore = 0;
  foreach ($secs as $s) {
    $head = strtolower($s['head'] . ' ' . $s['page']);
    $body = strtolower($s['text']);
    $score = 0;
    foreach ($words as $w) {
      $stem = strlen($w) > 4 ? substr($w, 0, strlen($w) - 1) : $w;
      if (strpos($head, $stem) !== false) $score += 3;
      $score += min(3, substr_count($body, $stem));
    }
    if ($score > $bestScore) { $bestScore = $score; $best = $s; }
  }
  if (!$best || $bestScore < 3) {
    return [
      'summary' => "I couldn't find that in the Project XCL guides. Try rewording it, browse the FAQ at https://projectxcl.com/?page_id=153, or ask in the community: t.me/projectxcl or discord.gg/yc9zTTuB73.",
    ];
  }
  $text = $best['text'];
  if (strlen($text) > 900) {
    $cut = substr($text, 0, 900);
    $dot = strrpos($cut, '. ');
    $text = ($dot !== false && $dot > 300) ? substr($cut, 0, $dot + 1) : $cut . '…';
  }
  $title = $best['head'] === $best['page'] ? $best['page'] : $best['head'];
  return [
    'summary' => $title . "\n\n" . $text . "\n\nFrom the Project XCL guide \"" . $best['page'] . '": ' . $best['link'],
  ];
}
