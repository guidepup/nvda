# Guidepup NVDA

[NVDA (NonVisual Desktop Access)](https://github.com/nvaccess/nvda) is a free, open source screen reader for Microsoft Windows. It is developed by NV Access in collaboration with a global community of contributors. To learn more about NVDA or download a copy, visit the main [NV Access](http://www.nvaccess.org/) website.

This repo hosts a built, portable copy of NVDA, configured for optimal use with Guidepup. This can be found in the [`./nvda`](./nvda) directory.

## Changes to NVDA

- `easeOfAccess.notify()` does nothing. NVDA calls it on start, and when NVDA is registered with the Windows Ease of Access Center (any machine that has NVDA installed) it simulates Win+U, which opens the Settings app on Windows 11 in front of the application under test. The portable NVDA here only exists to be driven by Guidepup, so it never signals the Ease of Access Center. It is applied by [`scripts/disable-ease-of-access-notify.py`](./scripts/disable-ease-of-access-notify.py), which the update workflow runs after every NVDA update.

## License

- [License](./LICENSE)
- [NVDA License](./nvda/documentation/copying.txt)
