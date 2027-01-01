# Knowledge base pages for projectxcl.com. Links written as kb:SLUG are resolved by
# the XCL Guide template at render time, so they keep working if a page moves.
# Each entry: slug -> (title, summary, html)

START = ("Start here", "New to XCL? Five steps from zero to your first XCL.", """
<p class="xg-lead">XCL is a scrypt proof-of-work coin built so that a miner on your desk still counts. You don't need to buy anything to start. Follow these steps in order. Each one takes a few minutes.</p>

<ol class="xg-journey">
<li><h3>Learn what XCL is</h3><p>A small, open, mineable coin based on Litecoin, with one-minute blocks, no dev fee and published holdings. The basics take two minutes to read.</p><p><a class="xg-btn" href="kb:what-is-xcl">What is XCL?</a></p></li>
<li><h3>Get a wallet</h3><p>Install XCL Core on Windows, Mac or Linux, or the XCL Wallet app on Android. Then write down your recovery phrase or back up your wallet file. It's the only way to get your coins back.</p><p><a class="xg-btn" href="kb:wallets">Choose a wallet</a></p></li>
<li><h3>Claim your first XCL</h3><p>The faucet gives 2 free XCL to each address every 24 hours, enough to try sending and receiving.</p><p><a class="xg-btn" href="kb:xcl-faucet">Use the faucet</a></p></li>
<li><h3>Mine it</h3><p>Point a scrypt ASIC, a GPU or a CPU at the public pool, which charges no fee. Pool miners get a 50% bonus on their weekly payouts until mid-March 2027. You can also earn XCL by completing bounties.</p><p><a class="xg-btn" href="kb:mining-pool">Start mining</a> <a class="xg-btn xg-btn-ghost" href="kb:bounties">See bounties</a></p></li>
<li><h3>Hold it, trade it, use it</h3><p>Keep your XCL in your own wallet. Trade it wallet to wallet with atomic swaps on the Gleec DEX, or accept it on your own site with Pay with XCL.</p><p><a class="xg-btn" href="https://dex.gleec.com/" target="_blank" rel="noopener">Gleec DEX</a> <a class="xg-btn xg-btn-ghost" href="kb:pay-with-xcl">Pay with XCL</a></p></li>
</ol>

<div class="xg-note"><b>Before you go further:</b> read <a href="kb:staying-safe">Staying safe</a>. No one from XCL will ever message you first or ask for your recovery phrase.</div>
<div class="xg-note"><b>Had XCL in the tip bot, or hold wXCL?</b> The tip bot is withdraw-only until March 5, 2027, and unwrapping wXCL to XCL is guaranteed until April 4, 2027, and we plan to keep it running after that while wXCL is outstanding. See <a href="kb:tip-bot">Tip bot: withdraw your balance</a> and <a href="kb:bridge">Unwrap wXCL to XCL</a>.</div>
<p>Questions along the way? Ask in the <a href="https://t.me/projectxcl" target="_blank" rel="noopener">XCL Telegram group</a> or the <a href="https://discord.gg/yc9zTTuB73" target="_blank" rel="noopener">Discord server</a>, and follow <a href="https://x.com/ProjectXCL" target="_blank" rel="noopener">@ProjectXCL</a> on X for news.</p>
""")

LEARN = ("Knowledge base", "Guides for every part of XCL: wallets, mining, payments, trading and staying safe.", """
<p class="xg-lead">Short, practical guides. New here? Begin with <a href="kb:start">Start here</a>.</p>
[xcl_kb_index]
""")

PAGES = {
"what-is-xcl": ("What is XCL?", "A quick overview of Project Excelsior (XCL).", """
<p class="xg-lead">XCL (Project Excelsior) is a proof-of-work cryptocurrency based on Litecoin. Anyone can mine it, and every coin can be traced on a public explorer.</p>
<h2>The short version</h2>
<ul>
<li><b>Mineable:</b> XCL uses scrypt, the same algorithm as Litecoin and Dogecoin. A laptop can mine it, and so can a scrypt ASIC.</li>
<li><b>Steady supply:</b> a new block every minute, 50 XCL per block. The reward halves every 2,102,400 blocks (about four years), up to about 210 million XCL in total.</li>
<li><b>Open books:</b> who holds what is published live, including the founder's coins, the bridge reserve and the community wallet. See the <a href="https://community.projectxcl.com/" target="_blank" rel="noopener">transparency page</a>.</li>
</ul>
<h2>Where to get it</h2>
<p>XCL isn't on a centralized exchange. You can mine it, claim it from the faucet, earn it with bounties, or trade for it wallet to wallet on the <a href="https://dex.gleec.com/" target="_blank" rel="noopener">Gleec DEX</a>.</p>
<h2>Where things stand</h2>
<p>XCL is a young network, and most coins mined so far were mined by the founder. That's why the project publishes holdings openly, set aside 100,000 XCL for the community, and runs a pool with no fee so new miners can catch up. You can check every number yourself.</p>
<p>ChaosSnail, an EVM network built by the same team, is a separate project with its own site at <a href="https://chaossnail.com/" target="_blank" rel="noopener">chaossnail.com</a>. You don't need it to mine, hold or use XCL.</p>
<p>Next: <a href="kb:wallets">Get a wallet</a>.</p>
"""),

"wallets": ("Wallets and recovery phrases", "Which XCL wallet to use and how to back it up.", """
<p class="xg-lead">A wallet holds the keys that control your XCL. Pick one below, then back it up before you receive anything.</p>
<h2>Choose a wallet</h2>
<table>
<tr><th>Wallet</th><th>Best for</th><th>Get it</th></tr>
<tr><td><b>XCL Core</b> (Windows, Mac, Linux)</td><td>Full node, solo mining, the most control</td><td><a href="https://github.com/projectxcl/projectxcl/releases/latest" target="_blank" rel="noopener">Download</a></td></tr>
<tr><td><b>XCL Wallet</b> (Android)</td><td>Everyday use on your phone</td><td><a href="https://github.com/projectxcl/androidwallet/releases" target="_blank" rel="noopener">Download APK</a></td></tr>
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
<tr><td>Pay with XCL invoices</td><td>3 confirmations</td></tr>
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
<p>Step-by-step guides: <a href="kb:antminer-l3">Antminer L3+ and L3++</a> and <a href="kb:mini-doge">Goldshell Mini DOGE</a> (with screenshots).</p>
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
<li><b>Early-miner bonus:</b> for 90 days, the community wallet adds 50% on top of your weekly pool payouts, up to 2,000 XCL per address per week. It's paid every Tuesday, and every payment is listed in the <a href="https://community.projectxcl.com/#ledger" target="_blank" rel="noopener">public ledger</a>.</li>
</ul>
<h2>Other pools and tools</h2>
<ul>
<li><b>Independent pools:</b> <a href="https://koboldpool.com/xcl/" target="_blank" rel="noopener">Kobold Pool</a> (<code>xcl.koboldpool.com:4280</code>, 0% fee) and <a href="https://zalmex.online/" target="_blank" rel="noopener">Zalmex</a> (<code>zalmex.online:3433</code>, password <code>c=XCL</code>, 0.5% fee) and <a href="https://theminershaven.org/coins/xcl/" target="_blank" rel="noopener">The Miners Haven</a> (<code>theminershaven.org:3931</code>, solo on <code>3941</code>, 2% fee) also mine XCL. They aren't run by Project XCL, and the early-miner bonus only counts payouts from pool.projectxcl.com.</li>
<li><b>Mining calculator:</b> <a href="https://kissmyhash.com/coins/xcl-project-excelsior" target="_blank" rel="noopener">Kiss My Hash</a> shows the current difficulty and how much XCL to expect per day for your hashrate.</li>
</ul>
<p>Prefer to mine alone? See <a href="kb:solo-mining">Solo mining with XCL Core</a>.</p>
"""),

"antminer-l3": ("Dust off your Antminer L3+ and mine XCL", "Point an old Antminer L3+ or L3++ at the XCL pool in about 15 minutes.", """
<p class="xg-lead">The Antminer L3+ was the scrypt miner of its day, and a lot of them are sitting in garages because Litecoin and Dogecoin outgrew them. On XCL, one L3+ is still a real part of the network. This guide gets yours from the shelf to mining XCL in about 15 minutes. The same steps work for the L3++.</p>

<h2>What you need</h2>
<ul>
<li><b>The L3+</b> with all four hash boards and both fans.</li>
<li><b>A power supply</b> that can deliver about 1,000 W at 12 V, with nine 6-pin PCIe plugs: two for each hash board and one for the control board. The Bitmain APW3 is the usual one.</li>
<li><b>An Ethernet cable</b> from the miner to your router or network switch.</li>
<li><b>A computer on the same network</b>, to open the miner's settings page in a browser.</li>
<li><b>An XCL address.</b> Step 1 shows how to get one.</li>
</ul>
<div class="xg-note"><b>Before you plug it in:</b> an L3+ draws about 800 W and is loud, around 70 dB, like a vacuum cleaner that never stops. A garage, basement or utility room works best. It uses about 19 kWh a day, so check what that costs where you live. XCL has no exchange price yet: mine it because you want to be part of the network, not to make a profit.</div>

<h2>Step 1: Get an XCL address</h2>
<p>Your mining rewards are paid to this address, so it must be one whose wallet you control.</p>
<ul>
<li><b>On a computer:</b> install XCL Core from the <a href="https://github.com/projectxcl/projectxcl/releases/latest" target="_blank" rel="noopener">releases page</a>. Open it, go to <b>Receive</b>, click <b>Create new receiving address</b> and copy the address. It starts with <code>xcl1</code>.</li>
<li><b>On Android:</b> install the XCL Wallet from its <a href="https://github.com/projectxcl/androidwallet/releases" target="_blank" rel="noopener">releases page</a> and copy your receive address.</li>
</ul>
<p>Write down your wallet's recovery words, or back up the wallet file, and keep it offline. See <a href="kb:wallets">Wallets and recovery phrases</a>.</p>

<h2>Step 2: Power and connect the miner</h2>
<ol>
<li>Blow the dust out first, especially from the fans and the hash board heat sinks. Years of dust is the most common reason an old L3+ runs hot.</li>
<li>Plug two 6-pin PCIe cables into each of the four hash boards and one into the control board. Every plug should click in fully.</li>
<li>Plug the Ethernet cable into the miner and into your router or switch.</li>
<li>Switch the power supply on. The fans spin up loudly, then settle once the miner has started, after a minute or two.</li>
</ol>
<p>Use Ethernet rather than Wi-Fi. Dropped Wi-Fi connections often look like pool errors.</p>

<h2>Step 3: Find the miner's IP address</h2>
<p>The miner gets its address from your router automatically. To find it, do either of these:</p>
<ul>
<li>Open your router's settings page and look at the list of connected devices for one named <b>antMiner</b> or similar.</li>
<li>Run Bitmain's <b>IP Reporter</b> tool on a computer on the same network, click <b>Start</b>, then press and hold the <b>IP Report</b> button on the miner's control board for about 5 seconds, until it beeps. The address pops up on your computer.</li>
</ul>
<p>The address looks like <code>192.168.0.105</code>. Type it into your browser's address bar.</p>

<h2>Step 4: Log in and change the password</h2>
<ol>
<li>Log in with the factory username <code>root</code> and password <code>root</code>.</li>
<li>Change the password right away, under the <b>System</b> (or <b>Administration</b>) tab. Anyone on your network can log in with the factory password and point your miner somewhere else.</li>
</ol>
<p>If the login doesn't work, someone changed it before you. Hold the miner's <b>Reset</b> button for about 10 seconds while it's running to go back to factory settings, then log in again.</p>

<h2>Step 5: Point it at the XCL pool</h2>
<p>Go to <b>Miner Configuration</b> and open <b>General Settings</b>. Fill in Pool 1:</p>
<table>
<tr><td>URL</td><td><code>stratum+tcp://pool.projectxcl.com:3334</code></td></tr>
<tr><td>Worker</td><td><code>YOUR_XCL_ADDRESS.l3</code> (your address, a dot, then any name for this miner)</td></tr>
<tr><td>Password</td><td><code>x</code></td></tr>
</table>
<p>Port <code>3334</code> is the pool port set up for ASICs. Leave Pools 2 and 3 empty, or add another XCL pool from the <a href="kb:mining-pool">pool guide</a> as a backup. Click <b>Save &amp; Apply</b>. The miner restarts its mining program, which takes about a minute.</p>

<h2>Step 6: Check that it's working</h2>
<ul>
<li>On the miner's <b>Miner Status</b> page, the pool should show <b>Alive</b>, and the <b>Accepted</b> count should keep climbing.</li>
<li>All four hash boards (chains) should show about 72 chips each with no <b>x</b> marks, and the speed should be around 500 MH/s.</li>
<li>After 10 to 15 minutes, enter your address under <b>My stats</b> on <a href="https://pool.projectxcl.com/" target="_blank" rel="noopener">pool.projectxcl.com</a> to see your hashrate there.</li>
</ul>
<p>Pool payouts unlock after 100 confirmations (about 100 minutes) and are sent every 10 minutes once you have at least 1 XCL. Until mid-March 2027, the early-miner bonus adds 50% to your weekly pool payouts, paid every Tuesday.</p>

<h2>If something's wrong</h2>
<table>
<tr><th>What you see</th><th>Try this</th></tr>
<tr><td>Pool shows <b>Dead</b></td><td>Check the URL and port for typos, and that the miner's network cable is plugged in. Make sure <code>stratum+tcp://</code> is at the start.</td></tr>
<tr><td>A hash board is missing or shows few chips</td><td>Power off, reseat both PCIe plugs on that board and its ribbon cable to the control board, then power on again. One dead board still lets the other three mine.</td></tr>
<tr><td>Very hot, or fans at full speed all the time</td><td>Clean the dust out, give it room to breathe, and keep the room under about 35 °C.</td></tr>
<tr><td>Lots of rejected shares</td><td>Use a wired connection, and check that the worker name has no spaces.</td></tr>
</table>

<h2>Got an L7 or L9?</h2>
<p>Newer Antminers set up the same way: find the IP, log in, then enter the same URL, worker and password under the pool settings. They're many times faster than an L3+, and very welcome on XCL.</p>

<p>Got your L3+ running? Post a photo in the <a href="https://t.me/projectxcl" target="_blank" rel="noopener">Telegram group</a> or the <a href="https://discord.gg/yc9zTTuB73" target="_blank" rel="noopener">Discord server</a>. Setup videos and guides for other miners can earn a <a href="kb:bounties">bounty</a>.</p>
"""),

"solo-mining": ("Solo mining with XCL Core", "Run your own node and mine without the pool.", """
<p class="xg-lead">Solo mining means your own node builds blocks, and you keep the whole 50 XCL reward when you find one. Payouts are less regular than on the pool.</p>
<h2>1. Run a node</h2>
<p>Install <a href="https://github.com/projectxcl/projectxcl/releases/latest" target="_blank" rel="noopener">XCL Core</a> and let it sync. It finds other nodes on its own through <code>seed.projectxcl.com</code>. The network port is <code>9888</code>, so open it on your router if you want to help others sync.</p>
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
<li>Pick an open bounty. For translations, check the board for the languages that are still open.</li>
<li>Open an issue on <a href="https://github.com/projectxcl/projectxcl/issues" target="_blank" rel="noopener">GitHub</a> to say what you plan to do, so work isn't duplicated. Read <a href="https://github.com/projectxcl/projectxcl/blob/master/CONTRIBUTING.md" target="_blank" rel="noopener">CONTRIBUTING.md</a> first.</li>
<li>Submit the work, usually as a pull request, with your XCL address.</li>
<li>Once it's reviewed, merged and live, the reward is sent and added to the <a href="https://community.projectxcl.com/#ledger" target="_blank" rel="noopener">public ledger</a>.</li>
</ol>
<p>Bounties are paid in XCL only, after the work is merged and live. We don't pay in advance, for previews, or in other currencies.</p>
<h2>Who owns your work</h2>
<p>Code you contribute is released under the MIT license, like the rest of the repository. For guides, videos, translations and other work that isn't code, you keep ownership and grant MemeCoins, LLC and its licensees a perpetual, worldwide, royalty-free license to use, copy, change and publish it.</p>
<div class="xg-note">Security bugs: please don't open a public issue. Report them privately through <a href="https://github.com/projectxcl/projectxcl/security" target="_blank" rel="noopener">GitHub's Security tab (Report a vulnerability)</a>, as described in <a href="https://github.com/projectxcl/projectxcl/blob/master/SECURITY.md" target="_blank" rel="noopener">SECURITY.md</a>. The largest bounty is for responsible disclosure.</div>
"""),

"tip-bot": ("Tip bot: withdraw your balance", "The tip bot is withdraw-only until March 5, 2027. Move your XCL to your own wallet.", """
<p class="xg-lead">XCL itself is not shutting down, and your coins are safe. The tip bot is operated by MemeCoins, LLC. It held balances for its users, so we're retiring it to keep XCL fully self-custody. It is <b>withdraw-only until March 5, 2027</b>.</p>
<h2>Withdraw your balance</h2>
<ol>
<li>Get an <code>xcl1…</code> address from your own wallet: <a href="kb:wallets">XCL Core or XCL Wallet for Android</a>.</li>
<li>On Telegram, send <code>/withdraw YOURADDRESS all</code> to <a href="https://t.me/XCLTIPBOT" target="_blank" rel="noopener">@XCLTIPBOT</a> in a private chat. On Discord, use <code>/withdraw</code> with <i>all</i> as the amount.</li>
<li>Only the 0.01 XCL network fee is taken. There's no minimum, and every balance fits within the daily limit.</li>
</ol>
<h2>What changed</h2>
<ul>
<li>Tips and new deposits are off. Coins sent to an old tip bot deposit address are still credited, so they can be withdrawn too.</li>
<li>Telegram and Discord balances are separate. Withdraw from each one you used.</li>
<li>After March 5, 2027 the bot stops answering commands.</li>
</ul>
<div class="xg-note"><b>Missed the date?</b> Your coins are not forfeited. Email <a href="mailto:dev@projectxcl.com">dev@projectxcl.com</a> with your Telegram or Discord username and the XCL address to pay, and we'll send them. We will never DM you first or ask for your keys or recovery phrase.</div>
"""),

"pay-with-xcl": ("Accept XCL with Pay with XCL", "Invoices, QR codes and payment webhooks for any site or product.", """
<p class="xg-lead">Pay with XCL lets a website or shop request an exact amount of XCL and get notified when it's paid.</p>
<h2>How a payment works</h2>
<ol>
<li>Your site creates an invoice through the API, for example 25 XCL for order #1042.</li>
<li>The customer sees a payment page with an address, the amount and a QR code.</li>
<li>After 3 confirmations, the invoice is marked paid and your site receives a signed webhook.</li>
<li>The XCL goes straight to a wallet you control. No one else holds it.</li>
</ol>
<h2>Run it yourself</h2>
<p>Pay with XCL is open source and self-hosted: you run the service next to your own XCL node, so payments land in your own wallet. Follow the <a href="https://github.com/projectxcl/projectxcl/blob/master/contrib/xcl-ops/pay/SELF-HOSTING.md" target="_blank" rel="noopener">self-hosting guide</a>. Questions? Ask <a href="https://t.me/Projectxcldev" target="_blank" rel="noopener">@Projectxcldev</a>.</p>
<p>Always confirm payments on your own server using the signed webhook or the invoice API. Never trust a "paid" message from the customer's browser.</p>

<div class="xg-note">Pay with XCL is self-hosted, open-source software. You run it on your own server, and payments go directly to your own wallet. Project XCL, LLC never holds merchant or customer funds. <a href="https://projectxcl.com/?page_id=123">Terms</a> &middot; <a href="https://projectxcl.com/?page_id=3">Privacy</a></div>
"""),

"bridge": ("Unwrap wXCL to XCL", "Bridge deposits are paused. Unwrapping wXCL to XCL 1:1 is guaranteed until April 4, 2027, and planned to continue after.", """
<p class="xg-lead">XCL itself is not changing. The XCL to wXCL bridge and its unwrap service are operated by MemeCoins, LLC. New XCL → wXCL bridge deposits are paused, and every wXCL can still be unwrapped to XCL, one for one. Unwrapping is <b>guaranteed until April 4, 2027</b>, and we plan to keep it running after that while wXCL is outstanding. If it ever stops, you can unwrap by emailing <a href="mailto:dev@projectxcl.com">dev@projectxcl.com</a>.</p>
<div class="xg-note"><b>Please don't send XCL to a bridge deposit address.</b> Nothing new is minted. If you already did, email <a href="mailto:dev@projectxcl.com">dev@projectxcl.com</a> with the transaction ID and we'll return it.</div>
<h2>wXCL in a ChaosSwap pool?</h2>
<p>Remove your liquidity first: open <a href="https://dex.chaossnail.com/" target="_blank" rel="noopener">dex.chaossnail.com</a>, connect the wallet you added liquidity from, open your position under <i>Pool</i> and remove 100%. Your wXCL and the other token come back to your wallet. You need a little CHAOS for gas.</p>
<h2>Unwrap</h2>
<ol>
<li>Open the <a href="https://projectxcl.com/?page_id=86">unwrap page</a> and connect MetaMask on the ChaosSnail network.</li>
<li>Enter your XCL address (from XCL Core or XCL Wallet for Android). Press <i>Max</i> to unwrap your whole balance, or enter an amount.</li>
<li>Confirm the burn in MetaMask. The XCL is sent to your address automatically once the burn has confirmed.</li>
</ol>
<p>Large amounts can take longer because of daily release limits. Nothing is lost while a payout waits. The reserve backing wXCL is on the <a href="https://community.projectxcl.com/#reserve" target="_blank" rel="noopener">transparency page</a>.</p>
<h2>How unwrapping works</h2>
<p>You can check every step yourself without connecting a wallet.</p>
<ol>
<li><b>You burn wXCL.</b> The unwrap page calls <code>burnToXCL(amount, xclAddress)</code> on the bridge contract <a href="https://explorer.chaossnail.com/address/0xf343b089b78b6838d693d4baacacf4c7f288da34" target="_blank" rel="noopener"><code>0xf343b089b78b6838d693d4baacacf4c7f288da34</code></a>. Your wXCL (token contract <a href="https://explorer.chaossnail.com/token/0xe0Bc89DD2236a8705CDb4D625961c498b0802AF0" target="_blank" rel="noopener"><code>0xe0Bc89DD2236a8705CDb4D625961c498b0802AF0</code></a>) is destroyed and the XCL address you entered is recorded on chain.</li>
<li><b>The bridge waits for confirmations.</b> After 12 ChaosSnail blocks (about 30 seconds), the bridge's payout service picks up the burn.</li>
<li><b>XCL is sent from the reserve.</b> The same amount of XCL is sent from the bridge reserve to your XCL address. Each burn is paid once; the service checks the reserve wallet for an existing payout before it sends.</li>
</ol>
<h2>Limits and timing</h2>
<ul>
<li>Most unwraps are paid within a few minutes of the burn.</li>
<li>Up to 10,000 XCL is released in any rolling 24 hours, across everyone. Burns beyond that wait in a queue, oldest first, and are paid as room frees up. A single burn over 10,000 XCL is paid on its own.</li>
<li>A single burn over 50,000 XCL is held for a manual check before it's paid. (All the wXCL still outstanding is well below this.)</li>
<li>If a payout hasn't arrived 24 hours after your burn confirmed, email <a href="mailto:dev@projectxcl.com">dev@projectxcl.com</a> with the burn transaction ID.</li>
</ul>
<h2>Check the bridge yourself</h2>
<ul>
<li><b>Status:</b> <a href="https://bridgecall.projectxcl.com/v1/health" target="_blank" rel="noopener">bridgecall.projectxcl.com/v1/health</a> shows <code>bridgePaused: true</code> (no new deposits) and <code>releasesPaused: false</code> (unwrapping is running).</li>
<li><b>Reserve:</b> the <a href="https://community.projectxcl.com/#reserve" target="_blank" rel="noopener">transparency page</a> lists every reserve address and its balance next to the wXCL supply. On December 29, 2026 the reserve held 4,754.70 XCL against 4,754.70 wXCL.</li>
<li><b>Deposits:</b> the old deposit-address service now answers <code>bridge_deposits_paused</code> and no longer issues addresses.</li>
</ul>
<h2>After April 4, 2027</h2>
<p>April 4, 2027 is the date we commit to. We plan to keep the unwrap page and automatic payouts running after that, for as long as wXCL is outstanding. If automatic unwrapping is ever switched off, you can still unwrap by emailing <a href="mailto:dev@projectxcl.com">dev@projectxcl.com</a> with your ChaosSnail address, your XCL address and the amount. Your wXCL is never forfeited, and any change will be announced here first.</p>
<p class="xg-muted">Last updated December 29, 2026.</p>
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
<p>The <a href="https://projectxcl.com/?page_id=86">unwrap page</a> can also add the network for you with its <i>Switch/Add Network</i> button.</p>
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
<tr><td>Tip bot (withdraw-only until March 5, 2027)</td><td><a href="https://t.me/XCLTIPBOT" target="_blank" rel="noopener">@XCLTIPBOT</a></td></tr>
<tr><td>X (Twitter)</td><td><a href="https://x.com/ProjectXCL" target="_blank" rel="noopener">@ProjectXCL</a></td></tr>
<tr><td>Code</td><td><a href="https://github.com/projectxcl" target="_blank" rel="noopener">github.com/projectxcl</a></td></tr>
</table>
Anything else using the XCL name, including look-alike usernames, is not us.</li>
<li><b>Keep your XCL in your own wallet.</b> XCL is self-custody: you hold your keys, and no service needs to hold coins for you.</li>
</ul>
<h2>Check an address</h2>
<p>If someone gives you an address they say belongs to the tip bot, faucet, pool, bridge or an invoice, check it first. Use the address checker on the <a href="https://projectxcl.com/#safety">homepage</a>, on the <a href="https://community.projectxcl.com/#official" target="_blank" rel="noopener">community page</a>, or in the XCL Wallet app.</p>
<p>If it says "Not an official XCL wallet" for an address someone claimed was official, it's a scam.</p>
"""),

"network-facts": ("Network facts", "XCL parameters for developers and node runners.", """
<h2>XCL</h2>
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
<tr><td>Current version</td><td><a href="https://github.com/projectxcl/projectxcl/releases/latest" target="_blank" rel="noopener">XCL Core 0.21.7.3</a></td></tr>
<tr><td>Explorer</td><td><a href="https://explorer.projectxcl.com/" target="_blank" rel="noopener">explorer.projectxcl.com</a></td></tr>
<tr><td>Pools</td><td><a href="https://pool.projectxcl.com/" target="_blank" rel="noopener">pool.projectxcl.com</a> (official), <a href="https://koboldpool.com/xcl/" target="_blank" rel="noopener">Kobold Pool</a>, <a href="https://zalmex.online/" target="_blank" rel="noopener">Zalmex</a> and <a href="https://theminershaven.org/coins/xcl/" target="_blank" rel="noopener">The Miners Haven</a> (independent)</td></tr>
<tr><td>Mining calculator</td><td><a href="https://kissmyhash.com/coins/xcl-project-excelsior" target="_blank" rel="noopener">Kiss My Hash</a> (independent: difficulty, expected XCL per GH/s, pools)</td></tr>
<tr><td>Pool tracker</td><td><a href="https://miningchamp.com/coin/project-excelsior" target="_blank" rel="noopener">MiningChamp</a> (independent: pools and hashrate)</td></tr>
</table>
"""),

"faq": ("FAQ", "Quick answers to common questions.", """
<h2>Is XCL on an exchange?</h2>
<p>Not on a centralized exchange. XCL trades wallet to wallet with atomic swaps on the <a href="https://dex.gleec.com/" target="_blank" rel="noopener">Gleec DEX</a>. You can also get XCL from the faucet, by mining, through bounties, or from other people.</p>
<h2>What is happening to the tip bot and the bridge?</h2>
<p>XCL is not shutting down. We're retiring the two services that held coins for people, to keep XCL fully self-custody. The tip bot is withdraw-only until March 5, 2027 (<a href="kb:tip-bot">how to withdraw</a>). Bridge deposits are paused. Unwrapping wXCL to XCL is guaranteed until April 4, 2027, and we plan to keep it running after that while wXCL is outstanding (<a href="kb:bridge">how to unwrap</a>). Missed a date? Email dev@projectxcl.com and we'll still send your coins.</p>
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
<p>Yes. XCL Core, the services behind the pool, faucet and payments, and the Android wallet are all on <a href="https://github.com/projectxcl" target="_blank" rel="noopener">GitHub</a>.</p>
<h2>Where can I ask questions?</h2>
<p>Join the <a href="https://t.me/projectxcl" target="_blank" rel="noopener">XCL Telegram group</a> or the <a href="https://discord.gg/yc9zTTuB73" target="_blank" rel="noopener">Discord server</a>, and follow <a href="https://x.com/ProjectXCL" target="_blank" rel="noopener">@ProjectXCL</a> on X for news.</p>
<h2>Something's broken or I have an idea.</h2>
<p>Open an issue on <a href="https://github.com/projectxcl/projectxcl/issues" target="_blank" rel="noopener">GitHub</a>. Useful bug reports can earn a bounty.</p>
"""),
}

SECTIONS = [
    ("The basics", ["what-is-xcl", "wallets", "addresses-and-confirmations"]),
    ("Get XCL", ["xcl-faucet", "mining-pool", "antminer-l3", "mini-doge", "solo-mining", "bounties"]),
    ("Use XCL", ["pay-with-xcl"]),
    ("Retiring services", ["tip-bot", "bridge"]),
    ("Stay safe", ["staying-safe"]),
    ("Reference", ["network-facts", "faq"]),
]
