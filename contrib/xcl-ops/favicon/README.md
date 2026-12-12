# XCL favicon

Made from the X emblem used in the projectxcl.com header (`$xh_logo_big` in wp-xcl-home/home-template.php).

| File | Use |
|---|---|
| favicon.ico | 16/32/48 px, served at /favicon.ico |
| favicon-32.png | browser tab |
| icon-192.png | Android / large tab |
| apple-touch-icon.png | iOS home screen (navy background) |
| site-icon-512.png | WordPress Site Icon (projectxcl.com, projectxcl.ai) |

Deploy to the static sites on the pool server (pool, faucet, community, pay) with:

    bash deploy.sh <commit>

It copies the files into each web root and adds the `<link>` tags to every `.html` file there that doesn't have them yet. Backups of changed HTML go to `/root/favicon-backup-<date>/`.
