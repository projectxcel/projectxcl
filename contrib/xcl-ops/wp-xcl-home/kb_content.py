# Knowledge base pages for projectxcl.com. Links written as kb:SLUG are resolved by
# the XCL Guide template at render time, so they keep working if a page moves.
# Each entry: slug -> (title, summary, html)

START = ("Start here", "New to XCL? Follow these five steps from zero to your first XCL and beyond.", """
<p class="xg-lead">XCL is a proof-of-work cryptocurrency that anyone can mine with an ordinary computer. You don't need to buy anything to get started. Follow these steps in order. Each one takes a few minutes.</p>

<ol class="xg-journey">
<li><h3>Learn what XCL is</h3><p>XCL is a small, open, mineable coin. Its sister network, ChaosSnail, is where you can build apps with it. The basics take two minutes to read.</p><p><a class="xg-btn" href="kb:what-is-xcl">What is XCL?</a></p></li>
<li><h3>Get a wallet</h3><p>Install XCL Core on Windows, Mac or Linux, or the XCL Wallet app on Android. Then write down your recovery phrase or back up your wallet file. It's the only way to get your coins back.</p><p><a class="xg-btn" href="kb:wallets">Choose a wallet</a></p></li>
<li><h3>Claim your first XCL</h3><p>The faucet gives 2 free XCL to each address every 24 hours. That's enough to try sending, tipping and the bridge.</p><p><a class="xg-btn" href="kb:xcl-faucet">Use the faucet</a></p></li>
<li><h3>Earn more</h3><p>Point a CPU, GPU or scrypt ASIC at the public pool, which charges no fee. Early pool miners get a 50% bonus for the first 90 days. You can also earn XCL by completing bounties.</p><p><a class="xg-btn" href="kb:mining-pool">Start mining</a> <a class="xg-btn xg-btn-ghost" href="kb:bounties">See bounties</a></p></li>
<li><h3>Use it</h3><p>Tip friends on Telegram, accept XCL on your site, or bridge to ChaosSnail and use it in apps.</p><p><a class="xg-btn" href="kb:tip-bot">Tip bot</a> <a class="xg-btn xg-btn-ghost" href="kb:pay-with-xcl">Pay with XCL</a> <a class="xg-btn xg-btn-ghost" href="kb:bridge">Bridge</a></p></li>
</ol>

<div class="xg-note"><b>Before you go further:</b> read <a href="kb:staying-safe">Staying safe</a>. No one from XCL will ever message you first or ask for your recovery phrase.</div>
<p>Questions along the way? Ask in the <a href="https://t.me/projectxcl" target="_blank" rel="noopener">XCL Telegram group</a> or the <a href="https://discord.gg/yc9zTTuB73" target="_blank" rel="noopener">Discord server</a>, and follow <a href="https://x.com/ProjectXCL" target="_blank" rel="noopener">@ProjectXCL</a> on X for news.</p>
""")

LEARN = ("Knowledge base", "Guides for every part of XCL: wallets, mining, tipping, payments, the bridge and staying safe.", """
<p class="xg-lead">Short, practical guides. New here? Begin with <a href="kb:start">Start here</a>.</p>
[xcl_kb_index]
""")

PAGES = {
"what-is-xcl": ("What is XCL?", "A quick overview of Project Excelsior (XCL), ChaosSnail and wXCL.", """
<p class="xg-lead">XCL (Project Excelsior) is a proof-of-work cryptocurrency based on Litecoin. Anyone can mine it, and every coin can be traced on a public explorer.</p>
<h2>The short version</h2>
<ul>
<li><b>Mineable:</b> XCL uses scrypt, the same algorithm as Litecoin and Dogecoin. A laptop can mine it, and so can a scrypt ASIC.</li>
<li><b>Steady supply:</b> a new block every minute, 50 XCL per block. The reward halves every 2,102,400 blocks (about four years), up to about 210 million XCL in total.</li>
<li><b>Open books:</b> who holds what is published live, including the founder's coins, the bridge reserve and the community wallet. See the <a href="https://community.projectxcl.com/" target="_blank" rel="noopener">transparency page</a>.</li>
</ul>
<h2>XCL, ChaosSnail and wXCL</h2>
<table>
<tr><th>Name</th><th>What it is</th></tr>
<tr><td><b>XCL</b></td><td>The main chain (Layer 1). This is the coin you mine and hold.</td></tr>
<tr><td><b>ChaosSnail</b></td><td>A separate EVM network (Layer 2) with 2-second blocks. It works with MetaMask, so you can use smart contracts and apps there.</td></tr>
<tr><td><b>wXCL</b></td><td>XCL on ChaosSnail. Each wXCL is backed by one XCL held by the bridge.</td></tr>
<tr><td><b>CHAOS</b></td><td>ChaosSnail's gas token, used to pay transaction fees there.</td></tr>
</table>
<h2>Where things stand</h2>
<p>XCL is a young network, and most coins mined so far were mined by the founder. That's why the project publishes holdings openly, set aside 100,000 XCL for the community, and runs a pool with no fee so new miners can catch up. You can check every number yourself.</p>
<p>Next: <a href="kb:wallets">Get a wallet</a>.</p>
"""),

"wallets": ("Wallets and recovery phrases", "Which XCL wallet to use and how to back it up.", """
<p class="xg-lead">A wallet holds the keys that control your XCL. Pick one below, then back it up before you receive anything.</p>
<h2>Choose a wallet</h2>
<table>
<tr><th>Wallet</th><th>Best for</th><th>Get it</th></tr>
<tr><td><b>XCL Core</b> (Windows, Mac, Linux)</td><td>Full node, solo mining, the most control</td><td><a href="https://github.com/projectxcel/projectxcl/releases/latest" target="_blank" rel="noopener">Download</a></td></tr>
<tr><td><b>XCL Wallet</b> (Android)</td><td>Everyday use on your phone, XCL and ChaosSnail</td><td><a href="https://github.com/projectxcel/androidwallet/releases" target="_blank" rel="noopener">Download APK</a></td></tr>
<tr><td><b>MetaMask</b></td><td>wXCL and apps on ChaosSnail only</td><td><a href="kb:add-to-metamask">Setup guide</a></td></tr>
</table>
<p>XCL addresses start with <code>xcl1</code>. You can create as many as you like. They're free.</p>
<h2>Back it up</h2>
<ul>
<li><b>XCL Wallet app:</b> write the 12-word recovery phrase on paper and keep it somewhere safe and offline. Anyone with those words can take your coins. If you lose them and your phone, the coins are gone.</li>
<li><b>XCL Core:</b> use <i>File → Backup Wallet</i> and keep the file somewhere safe. If you set a password with <i>Settings → Encrypt Wallet</i>, don't forget it. No one can reset it.</li>
</ul>
<div class="xg-note">Never type your recovery phrase into a website, chat or form. Real XCL tools never ask for it.</div>
<h2>Mac first launch</h2>
<p>XCL Core for Mac isn't signed by Apple yet. The first time you open it, right-click the app and choose <i>Open</i>. Choose the Apple Silicon download for M1–M4 Macs, or the Intel download for older Macs.</p>
<p>Next: <a href="kb:xcl-faucet">Claim free XCL</a>.</p>
"""),

"addresses-and-confirmations": ("Addresses, fees and confirmations", "How sending works and how long XCL takes to arrive.", """
<p class="xg-lead">Sending XCL works like Bitcoin or Litecoin: you send to an address, pay a small network fee, and the payment gets more secure with each new block.</p>
<h2>Addresses</h2>
<p>Most XCL addresses start with <code>xcl1</code>. Some older addresses start with <code>X</code>. Always copy and paste addresses, or scan a QR code, and check the first and last few characters before you send.</p>
<h2>Fees</h2>
<p>Every transaction pays a small fee to the miner who includes it. Right now fees are tiny: 1–2 satoshis per byte is plenty, and a normal payment costs well under 0.001 XCL.</p>
<h2>Confirmations</h2>
<p>A new block arrives about every minute. Each block on top of your transaction is one confirmation.</p>
<table>
<tr><th>Where</th><th>Credited after</th></tr>
<tr><td>Your own wallet</td><td>Shows at once as pending, safe after a few confirmations</td></tr>
<tr><td>Tip bot deposits</td><td>3 confirmations (about 3 minutes)</td></tr>
<tr><td>Pay with XCL invoices</td><td>3 confirmations</td></tr>
<tr><td>Bridge to wXCL</td><td>10 confirmations up to 100 XCL, 60 up to 1,000, 240 up to 5,000, 1,440 above that</td></tr>
<tr><td>Mining rewards</td><td>100 confirmations (about 100 minutes)</td></tr>
</table>
<p>You can look up any address or transaction on the <a href="https://explorer.projectxcl.com/" target="_blank" rel="noopener">XCL explorer</a>.</p>
"""),

"xcl-faucet": ("Free XCL from the faucet", "Claim 2 XCL every 24 hours to try things out.", """
<p class="xg-lead">The XCL faucet gives 2 XCL to any address once every 24 hours. It's paid from the community wallet, so new people can try XCL without buying anything.</p>
<ol>
<li>Get an <code>xcl1…</code> address from <a href="kb:wallets">your wallet</a>.</li>
<li>Open <a href="https://faucet.projectxcl.com/" target="_blank" rel="noopener">faucet.projectxcl.com</a> and paste the address.</li>
<li>Click claim. Your browser does a few seconds of work to prove you're not a bot, then the 2 XCL are sent.</li>
<li>The payment appears in your wallet right away and confirms within a minute or two.</li>
</ol>
<h2>Limits</h2>
<ul>
<li>One claim per address and per internet connection every 24 hours.</li>
<li>The faucet pays out up to 200 XCL per day in total. If it says the daily limit is reached, try again tomorrow.</li>
</ul>
<div class="xg-note"><b>Looking for CHAOS gas for ChaosSnail?</b> That's a different faucet: <a href="https://faucet.chaossnail.com/" target="_blank" rel="noopener">faucet.chaossnail.com</a>.</div>
<p>Next: <a href="kb:mining-pool">Start mining</a>.</p>
"""),

"mining-pool": ("Mine XCL on the pool", "Point any scrypt miner at pool.projectxcl.com. No fee, no sign-up.", """
<p class="xg-lead">The public pool has no fee and uses PPLNS payouts. Your XCL address is your username, so there's nothing to sign up for.</p>
<h2>Settings</h2>
<table>
<tr><th>Hardware</th><th>Pool URL</th></tr>
<tr><td>CPU, GPU, small miners</td><td><code>stratum+tcp://pool.projectxcl.com:3333</code></td></tr>
<tr><td>Scrypt ASICs (L3+, L7, Mini DOGE…)</td><td><code>stratum+tcp://pool.projectxcl.com:3334</code></td></tr>
</table>
<p><b>Username:</b> <code>YOUR_XCL_ADDRESS.worker1</code> (the part after the dot is an optional worker name) &nbsp; <b>Password:</b> <code>x</code></p>
<h2>Mining with a CPU</h2>
<ol>
<li>Download <a href="https://github.com/JayDDee/cpuminer-opt/releases" target="_blank" rel="noopener">cpuminer-opt</a> for your system.</li>
<li>Run it with your own address:
<pre>cpuminer -a scrypt -o stratum+tcp://pool.projectxcl.com:3333 -u YOUR_XCL_ADDRESS.cpu1 -p x</pre></li>
<li>Leave it running. Shares show up as "accepted".</li>
</ol>
<h2>Getting paid</h2>
<ul>
<li>Enter your address under <i>My stats</i> on <a href="https://pool.projectxcl.com/" target="_blank" rel="noopener">the pool site</a> to see your hashrate and balance.</li>
<li>A block's reward unlocks after 100 confirmations (about 100 minutes). Payments then run every 10 minutes once you have at least 1 XCL.</li>
<li><b>Early-miner bonus:</b> for 90 days, the community wallet adds 50% on top of your weekly pool payouts, up to 2,000 XCL per address per week. It's paid every Monday, and every payment is listed in the <a href="https://community.projectxcl.com/#ledger" target="_blank" rel="noopener">public ledger</a>.</li>
</ul>
<p>Prefer to mine alone? See <a href="kb:solo-mining">Solo mining with XCL Core</a>.</p>
"""),

"solo-mining": ("Solo mining with XCL Core", "Run your own node and mine without the pool.", """
<p class="xg-lead">Solo mining means your own node builds blocks, and you keep the whole 50 XCL reward when you find one. Payouts are less regular than on the pool.</p>
<h2>1. Run a node</h2>
<p>Install <a href="https://github.com/projectxcel/projectxcl/releases/latest" target="_blank" rel="noopener">XCL Core</a> and let it sync. It finds other nodes on its own through <code>seed.projectxcl.com</code>. The network port is <code>9888</code>, so open it on your router if you want to help others sync.</p>
<h2>2. Mine from the console</h2>
<p>In XCL Core, open <i>Window → Console</i> (or use <code>projectxcl-cli</code>) and run:</p>
<pre>generatetoaddress 1 YOUR_XCL_ADDRESS</pre>
<p>Each call tries to mine one block to your address. To keep mining, run it in a loop. For example, in a Windows batch file:</p>
<pre>:loop
projectxcl-cli generatetoaddress 1 YOUR_XCL_ADDRESS
goto loop</pre>
<p>The built-in miner uses one CPU core. For faster hardware, the <a href="kb:mining-pool">pool</a> is the easier option.</p>
<h2>3. Wait for maturity</h2>
<p>New block rewards can be spent after 100 confirmations.</p>
"""),

"bounties": ("Bounties", "Earn XCL from the community wallet by doing useful work.", """
<p class="xg-lead">Bounties pay XCL from the community wallet for work that helps the network grow. Every payment is published with its transaction.</p>
<p>See the current list, with rewards, on the <a href="https://community.projectxcl.com/#bounties" target="_blank" rel="noopener">bounty board</a>. Examples include running a public node for 30 days, writing a mining guide for a specific ASIC, recording a setup video, translating the pool or faucet page, and reporting bugs or security issues.</p>
<h2>How it works</h2>
<ol>
<li>Pick an open bounty and do the work.</li>
<li>Post your proof (a link, a node address, a report) in the <a href="https://t.me/projectxcl" target="_blank" rel="noopener">Telegram group</a> or send it to <a href="https://t.me/Projectxcldev" target="_blank" rel="noopener">@Projectxcldev</a>, along with the XCL address to pay.</li>
<li>Once it's checked, the reward is sent and added to the <a href="https://community.projectxcl.com/#ledger" target="_blank" rel="noopener">public ledger</a>.</li>
</ol>
<div class="xg-note">Security bugs: please report them privately to <a href="https://t.me/Projectxcldev" target="_blank" rel="noopener">@Projectxcldev</a> first, not in the group. The largest bounty is for responsible disclosure.</div>
"""),

"tip-bot": ("Tip XCL on Telegram", "Send small amounts of XCL to anyone in a Telegram chat with @XCLTIPBOT.", """
<p class="xg-lead"><a href="https://t.me/XCLTIPBOT" target="_blank" rel="noopener">@XCLTIPBOT</a> lets you tip XCL in Telegram chats. Deposits and withdrawals are real XCL transactions.</p>
<h2>Get started</h2>
<ol>
<li>Open a private chat with <a href="https://t.me/XCLTIPBOT" target="_blank" rel="noopener">@XCLTIPBOT</a> and send <code>/deposit</code>. The bot replies with your personal deposit address.</li>
<li>Send a small amount of XCL to it. It's credited after 3 confirmations. Check with <code>/balance</code>.</li>
<li>In a group, reply to someone's message with <code>/tip 5</code>, or use <code>/tip @username 5</code>. To tip privately, send <code>/tip @username 5</code> to the bot in a direct message.</li>
<li>Withdraw any time with <code>/withdraw ADDRESS AMOUNT</code>.</li>
</ol>
<h2>On Discord</h2>
<p>Add <b>XCL Tip Bot</b> to a server, or use it in the official XCL server. Type <code>/tip</code>, pick the person and enter an amount. Set <code>private</code> to <i>True</i> and only you and the person you tip will know. <code>/balance</code>, <code>/deposit</code> and <code>/withdraw</code> only show their answers to you. Your Discord and Telegram balances are separate.</p>
<h2>Getting notified</h2>
<p>When someone tips you, the bot sends you a direct message saying who tipped you and how much, even if the tip wasn't public. On Telegram this works once you've started a chat with @XCLTIPBOT.</p>
<h2>Limits</h2>
<table>
<tr><td>Tips</td><td>0.01 to 10,000 XCL</td></tr>
<tr><td>Withdrawals</td><td>Minimum 1 XCL, 0.01 XCL fee, up to 5,000 XCL per day</td></tr>
</table>
<div class="xg-note"><b>The bot holds your tip balance for you.</b> Keep only small amounts there and withdraw anything you want to keep. The real bot is <b>@XCLTIPBOT</b>. The only message it sends on its own is a notice that someone tipped you. Those notices never have links or ask you to do anything, and the bot never asks for keys or passwords. You can check any deposit address with the <a href="kb:staying-safe">address checker</a>.</div>
"""),

"pay-with-xcl": ("Accept XCL with Pay with XCL", "Invoices, QR codes and payment webhooks for any site or product.", """
<p class="xg-lead">Pay with XCL lets a website or shop request an exact amount of XCL and get notified when it's paid.</p>
<h2>How a payment works</h2>
<ol>
<li>Your site creates an invoice through the API, for example 25 XCL for order #1042.</li>
<li>The customer sees a payment page with an address, the amount and a QR code.</li>
<li>After 3 confirmations, the invoice is marked paid and your site receives a signed webhook.</li>
<li>With a hosted merchant account, the XCL is forwarded automatically to your own payout address.</li>
</ol>
<h2>Two ways to use it</h2>
<table>
<tr><th>Option</th><th>Good for</th></tr>
<tr><td><b>Hosted merchant account</b> on pay.projectxcl.com</td><td>Getting started quickly. Message <a href="https://t.me/Projectxcldev" target="_blank" rel="noopener">@Projectxcldev</a> on Telegram with your site and the XCL address to pay out to. Accounts are approved by the team.</td></tr>
<tr><td><b>Self-hosted</b></td><td>Full control. Run the same open-source service next to your own XCL node, using the <a href="https://github.com/projectxcel/projectxcl/blob/master/contrib/xcl-ops/pay/SELF-HOSTING.md" target="_blank" rel="noopener">self-hosting guide</a>.</td></tr>
</table>
<p>Always confirm payments on your own server using the signed webhook or the invoice API. Never trust a "paid" message from the customer's browser.</p>
"""),

"bridge": ("Bridge XCL to ChaosSnail (wXCL)", "Move XCL onto ChaosSnail as wXCL and back again.", """
<p class="xg-lead">The bridge turns XCL into wXCL on ChaosSnail, one for one, and back again. Every wXCL is backed by XCL held by the bridge, and you can check the reserve live.</p>
<h2>Before you start</h2>
<ul>
<li>Set up MetaMask with the ChaosSnail network: <a href="kb:add-to-metamask">Add ChaosSnail to MetaMask</a>.</li>
<li>Get a little CHAOS for gas from <a href="https://faucet.chaossnail.com/" target="_blank" rel="noopener">faucet.chaossnail.com</a>. You need it to burn wXCL later.</li>
</ul>
<h2>XCL → wXCL</h2>
<ol>
<li>Open the <a href="https://projectxcl.com/#bridge">bridge</a> and connect MetaMask.</li>
<li>Copy the XCL deposit address it shows you. It's tied to your MetaMask address.</li>
<li>Send XCL to it from your own wallet. Don't send directly from an exchange.</li>
<li>wXCL is minted to your MetaMask address once the deposit has enough confirmations (see below).</li>
</ol>
<h2>How long deposits take</h2>
<table>
<tr><th>Deposit</th><th>wXCL minted after</th></tr>
<tr><td>Up to 100 XCL</td><td>10 confirmations (about 10 minutes)</td></tr>
<tr><td>100 to 1,000 XCL</td><td>60 confirmations (about 1 hour)</td></tr>
<tr><td>1,000 to 5,000 XCL</td><td>240 confirmations (about 4 hours)</td></tr>
<tr><td>Over 5,000 XCL</td><td>1,440 confirmations (about 1 day)</td></tr>
</table>
<p>It's all automatic: no one has to approve your deposit. The XCL network is still small, so bigger deposits wait longer to keep the bridge safe. A deposit can also wait longer when:</p>
<ul>
<li><b>A lot was bridged recently.</b> The bridge mints at most 2,000 XCL in any 24 hours. Deposits beyond that wait in line and mint in order as room frees up.</li>
<li><b>Mining power drops suddenly.</b> Confirmations only count for the real mining work behind them, so a deposit may wait until mining picks up again. If it doesn't, the deposit still mints after 3 times its confirmations and 24 hours.</li>
<li><b>The network rewrites recent blocks.</b> Minting stops for a few hours, then resumes by itself.</li>
</ul>
<p>Nothing is lost while a deposit waits. These limits will relax as more miners join.</p>
<h2>wXCL → XCL</h2>
<ol>
<li>On the bridge, choose <i>Burn</i>, enter your XCL address and the amount.</li>
<li>Confirm the burn in MetaMask. The bridge sends XCL to your address.</li>
</ol>
<p>Use the <i>Status</i> box on the bridge with a transaction ID to follow a transfer. Reserves are on the <a href="https://community.projectxcl.com/#reserve" target="_blank" rel="noopener">transparency page</a>.</p>
"""),

"add-to-metamask": ("Add ChaosSnail to MetaMask", "Network settings for ChaosSnail in MetaMask and other EVM wallets.", """
<p class="xg-lead">ChaosSnail works with MetaMask and other EVM wallets. Add the network once, and wXCL and ChaosSnail apps will work.</p>
<h2>Network settings</h2>
<table>
<tr><td>Network name</td><td><code>ChaosSnail</code></td></tr>
<tr><td>RPC URL</td><td><code>https://rpc.chaossnail.com</code></td></tr>
<tr><td>Chain ID</td><td><code>13371337</code></td></tr>
<tr><td>Currency symbol</td><td><code>CHAOS</code></td></tr>
<tr><td>Block explorer</td><td><code>https://explorer.chaossnail.com</code></td></tr>
</table>
<h2>Steps</h2>
<ol>
<li>In MetaMask, open the network menu and choose <i>Add network</i>, then <i>Add a network manually</i>.</li>
<li>Enter the settings above and save.</li>
<li>Get free CHAOS for gas from <a href="https://faucet.chaossnail.com/" target="_blank" rel="noopener">faucet.chaossnail.com</a>.</li>
<li>To see wXCL, import the token by its contract address: <code>0xe0Bc89DD2236a8705CDb4D625961c498b0802AF0</code>.</li>
</ol>
<p>The <a href="https://projectxcl.com/#bridge">bridge</a> can also add the network for you with its <i>Switch/Add Network</i> button.</p>
"""),

"staying-safe": ("Staying safe", "How to spot scams and protect your XCL.", """
<p class="xg-lead">Scammers copy names and logos of real projects. A few habits keep you safe.</p>
<h2>The rules</h2>
<ul>
<li><b>Never share your recovery phrase or private keys.</b> No real XCL service will ever ask for them.</li>
<li><b>No one from XCL will message you first,</b> not even @Projectxcldev. If you need help, ask in the <a href="https://t.me/projectxcl" target="_blank" rel="noopener">Telegram group</a> or open a ticket in the <a href="https://discord.gg/yc9zTTuB73" target="_blank" rel="noopener">Discord server</a>. There's no giveaway that needs a deposit.</li>
<li><b>Use official links only.</b> Note the spellings: <b>projectxcl</b>.com is the main site, and <b>projectxcel</b>.com is the project's original site.
<table>
<tr><td>Websites</td><td>projectxcl.com and its subdomains (pool, faucet, community, pay, explorer), plus projectxcel.com, projectxcl.ai and chaossnail.com</td></tr>
<tr><td>Telegram group</td><td><a href="https://t.me/projectxcl" target="_blank" rel="noopener">t.me/projectxcl</a></td></tr>
<tr><td>Discord server</td><td><a href="https://discord.gg/yc9zTTuB73" target="_blank" rel="noopener">discord.gg/yc9zTTuB73</a></td></tr>
<tr><td>Team on Telegram</td><td><a href="https://t.me/Projectxcldev" target="_blank" rel="noopener">@Projectxcldev</a></td></tr>
<tr><td>Tip bot</td><td><a href="https://t.me/XCLTIPBOT" target="_blank" rel="noopener">@XCLTIPBOT</a></td></tr>
<tr><td>X (Twitter)</td><td><a href="https://x.com/ProjectXCL" target="_blank" rel="noopener">@ProjectXCL</a></td></tr>
<tr><td>Code</td><td><a href="https://github.com/projectxcel" target="_blank" rel="noopener">github.com/projectxcel</a></td></tr>
</table>
Anything else using the XCL name, including look-alike usernames, is not us. Discord isn't set up yet. When it is, it will be listed here first.</li>
<li><b>Keep only small amounts in custodial services</b> like the tip bot.</li>
</ul>
<h2>Check an address</h2>
<p>If someone gives you an address they say belongs to the tip bot, faucet, pool, bridge or an invoice, check it first. Use the address checker on the <a href="https://projectxcl.com/#safety">homepage</a>, on the <a href="https://community.projectxcl.com/#official" target="_blank" rel="noopener">community page</a>, or in the XCL Wallet app.</p>
<p>If it says "Not an official XCL wallet" for an address someone claimed was official, it's a scam.</p>
"""),

"network-facts": ("Network facts", "XCL and ChaosSnail parameters for developers and node runners.", """
<h2>XCL (Layer 1)</h2>
<table>
<tr><td>Algorithm</td><td>Scrypt proof-of-work</td></tr>
<tr><td>Block time</td><td>1 minute, with per-block difficulty adjustment (LWMA)</td></tr>
<tr><td>Stall protection</td><td>If no block is found for 30 minutes, difficulty halves, then halves again every 5 minutes (never below the minimum)</td></tr>
<tr><td>Block reward</td><td>50 XCL, halving every 2,102,400 blocks</td></tr>
<tr><td>Maximum supply</td><td>About 210.24 million XCL</td></tr>
<tr><td>Coinbase maturity</td><td>100 blocks</td></tr>
<tr><td>Address prefix</td><td><code>xcl1</code> (bech32), <code>X</code> (legacy)</td></tr>
<tr><td>P2P / RPC ports</td><td><code>9888</code> / <code>9332</code></td></tr>
<tr><td>Genesis block hash</td><td><code style="word-break:break-all">94e01e42b72f879cb8db253ce2d74b749c338e73e428aff2bf6dd75db6ddf316</code></td></tr>
<tr><td>Network magic</td><td><code>c7 c8 c5 ad</code></td></tr>
<tr><td>DNS seed</td><td><code>seed.projectxcl.com</code></td></tr>
<tr><td>Current version</td><td><a href="https://github.com/projectxcel/projectxcl/releases/latest" target="_blank" rel="noopener">XCL Core 0.21.7.1</a></td></tr>
<tr><td>Explorer</td><td><a href="https://explorer.projectxcl.com/" target="_blank" rel="noopener">explorer.projectxcl.com</a></td></tr>
</table>
<h2>ChaosSnail (Layer 2)</h2>
<table>
<tr><td>Type</td><td>EVM-compatible</td></tr>
<tr><td>Block time</td><td>About 2 seconds</td></tr>
<tr><td>Chain ID</td><td><code>13371337</code></td></tr>
<tr><td>RPC</td><td><code>https://rpc.chaossnail.com</code></td></tr>
<tr><td>Gas token</td><td>CHAOS</td></tr>
<tr><td>CHAOS block reward</td><td>0.1 CHAOS per block (half to the validator, half to the gas faucet), 20% less each year (every 15,768,000 blocks)</td></tr>
<tr><td>CHAOS supply</td><td>About 118,000 as of December 2026: 3,000 at launch, a one-time 100,000 to the gas faucet, and block rewards since block 15,053,700</td></tr>
<tr><td>CHAOS max supply</td><td>About 7.99 million, ever (rewards level off near 7.88 million, plus the 103,000 at the start)</td></tr>
<tr><td>wXCL contract</td><td><code>0xe0Bc89DD2236a8705CDb4D625961c498b0802AF0</code></td></tr>
<tr><td>Explorer</td><td><a href="https://explorer.chaossnail.com/" target="_blank" rel="noopener">explorer.chaossnail.com</a></td></tr>
</table>
"""),

"faq": ("FAQ", "Quick answers to common questions.", """
<h2>Is XCL on an exchange?</h2>
<p>Not yet. You can get XCL from the faucet, by mining, through bounties, or from other people. On ChaosSnail, wXCL trades on ChaosSwap.</p>
<h2>How much CHAOS is there?</h2>
<p>CHAOS is ChaosSnail's gas coin. About 118,000 CHAOS exists as of December 2026, and most of it sits in the <a href="https://faucet.chaossnail.com/" target="_blank" rel="noopener">gas faucet</a> so anyone can get free gas. Each ChaosSnail block creates 0.1 CHAOS, and that drops 20% every year, so the total can never go past about 7.99 million. Details are on the <a href="kb:network-facts">Network facts</a> page.</p>
<p>CHAOS is free gas, not a trading token. There is no official CHAOS/wXCL market, and ChaosSwap doesn't list or route one. If you see a CHAOS/wXCL pool somewhere, it isn't ours, so don't add wXCL to it.</p>
<h2>Which XCL token on ChaosSnail is the real one?</h2>
<p>Only <b>wXCL</b> (Wrapped XCL) at <code>0xe0Bc89DD2236a8705CDb4D625961c498b0802AF0</code>. It is minted by the bridge, and every wXCL is backed by one XCL. The ChaosSnail explorer also shows an older token named "ProjectExcelsior" with the symbol XCL. That was an early test token made before the bridge existed. It isn't backed by anything, can't be bridged, and isn't part of Project XCL. The XCL mobile wallet marks the real wXCL with a ✓ and warns about other tokens that use the XCL name.</p>
<h2>Do I need to buy anything?</h2>
<p>No. A normal computer can mine XCL, and the faucet gives free XCL every day.</p>
<h2>Who holds the most XCL?</h2>
<p>The founder mined most of the early supply. Every large holder is listed openly on the <a href="https://community.projectxcl.com/" target="_blank" rel="noopener">transparency page</a>, and 100,000 XCL is set aside in a public community wallet for miners and contributors.</p>
<h2>Why does the founder have thousands of addresses?</h2>
<p>Before the pool existed, the founder mined solo with XCL Core's built-in miner. Core pays every block to a new address from its wallet, so each block left its own address holding about 50 XCL. They're all one wallet, and the transparency page adds them up as one holder.</p>
<h2>I have coins from "XCL V1." Are they still valid?</h2>
<p>No. V1 was a public test network. It was announced as a test, and its coins were never meant to carry value. When testing finished, that network was shut down, and the current XCL chain started fresh on April 8, 2025. It has its own genesis block and network settings, so V1 coins, blocks and wallets don't work on it, and current nodes reject V1 data automatically. You can check the current chain's identifiers on the <a href="kb:network-facts">Network facts</a> page, and the dated record is on the <a href="https://projectxcel.com/" target="_blank" rel="noopener">project history</a> site.</p>
<p>If anyone offers "V1 XCL" or says they're reviving it, that isn't Project XCL. The only official channels are projectxcl.com, the <a href="https://t.me/projectxcl" target="_blank" rel="noopener">XCL Telegram group</a>, the <a href="https://discord.gg/yc9zTTuB73" target="_blank" rel="noopener">Discord server</a>, @Projectxcldev on Telegram and <a href="https://x.com/ProjectXCL" target="_blank" rel="noopener">@ProjectXCL</a> on X.</p>
<h2>My balance shows 0 after sending to my wallet.</h2>
<p>Wait a minute for the next block, then refresh. Look up the transaction on the <a href="https://explorer.projectxcl.com/" target="_blank" rel="noopener">explorer</a> to see its confirmations.</p>
<h2>I mined on the pool but haven't been paid.</h2>
<p>Block rewards need 100 confirmations, and payouts start once you reach 1 XCL. Check <i>My stats</i> on the pool site for your pending balance.</p>
<h2>Is the code open source?</h2>
<p>Yes. XCL Core, the services behind the pool, faucet, tip bot and payments, and the Android wallet are all on <a href="https://github.com/projectxcel" target="_blank" rel="noopener">GitHub</a>.</p>
<h2>Where can I ask questions?</h2>
<p>Join the <a href="https://t.me/projectxcl" target="_blank" rel="noopener">XCL Telegram group</a> or the <a href="https://discord.gg/yc9zTTuB73" target="_blank" rel="noopener">Discord server</a>, and follow <a href="https://x.com/ProjectXCL" target="_blank" rel="noopener">@ProjectXCL</a> on X for news.</p>
<h2>Something's broken or I have an idea.</h2>
<p>Open an issue on <a href="https://github.com/projectxcel/projectxcl/issues" target="_blank" rel="noopener">GitHub</a>. Useful bug reports can earn a bounty.</p>
"""),
}

SECTIONS = [
    ("The basics", ["what-is-xcl", "wallets", "addresses-and-confirmations"]),
    ("Get XCL", ["xcl-faucet", "mining-pool", "solo-mining", "bounties"]),
    ("Use XCL", ["tip-bot", "pay-with-xcl", "bridge", "add-to-metamask"]),
    ("Stay safe", ["staying-safe"]),
    ("Reference", ["network-facts", "faq"]),
]
