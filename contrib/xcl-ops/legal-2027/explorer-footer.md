# Explorer footer (explorer.projectxcl.com)

The explorer runs on the newnewxcl droplet. On publish day, change its footer text to:

> Project XCL Explorer · Operated by Project XCL, LLC under license from MemeCoins, LLC · [Terms](https://projectxcl.com/?page_id=123) · [Privacy](https://projectxcl.com/?page_id=3)

Find the current line with:

```
grep -rn "Operated by MemeCoins" /root/explorer/views /root/explorer/settings.json 2>/dev/null
```

Back up the file before editing, then restart the explorer service.
