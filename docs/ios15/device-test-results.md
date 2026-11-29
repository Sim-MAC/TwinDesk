# iOS 15 device test results

## Reported run

- Report date: 2026-11-29
- Device / OS: iPhone 7, iOS 15.8.8, jailbroken with palera1n.
- App version: 3.2.1 in `ios/project.yml`; the installed IPA's metadata was not supplied.
- Build number: not verified. Installed from [GitHub Actions run 45160071350, artifact 14811265125](https://github.com/Sim-MAC/TwinDesk/actions/runs/45160071350/artifacts/14811265125).
- Installation: unsigned IPA sideloaded successfully through TrollStore, according to the user.
- Failures: Safari Share Extension requires the main app's local listener; More › Shortcuts crashed once (see follow-up below).

## Confirmed by user

| Check | Result | Notes |
|---|---|---|
| Install and open | Passed | Successful TrollStore sideload was reported; reaching the tested features implies the app opened. |
| Pairing | Passed | Pairing worked. QR-specific pairing and reconnect after relaunch were not separately described. |
| Connection | Passed | Reported working. |
| File sharing | Passed | General file sharing worked. Safari's Share Extension route failed when TwinDesk was not running. |
| Screen sharing | Passed | Reported working. The exact Broadcast Extension entry route was not specified. |
| AirPlay | Passed | Reported working. |
| Clipboard sharing | Passed | Reported working. |
| Photos | Passed | Reported working; picker route not specified. |
| Remote | Passed | Reported working. |

## Issues and follow-up

- **Safari Share sheet → TwinDesk:** The extension displayed “TwinDesk isn’t running” and asked to open TwinDesk, then share again. This matches the implementation: the extension sends items to the main app over `127.0.0.1:47831`; iOS does not let this extension launch the app. Keep TwinDesk running in the background with General › Stay connected enabled, then retry. Whether it still fails in that state is unverified.
- **More › Shortcuts:** Opening the page crashed the app. The page requested Siri authorization every time it appeared, although merely viewing it does not need authorization; that request has been removed. Rebuild and retry this page on the device. The crash cause is not confirmed without a device crash log.

## Still to verify on the device

- Safari Share Extension again with TwinDesk open in the background and Stay connected enabled; also test sharing a file or photo from another app.
- More › Shortcuts after installing a build with the authorization request removed.
- Discovery and reconnect after closing/relaunching TwinDesk.
- Media controls and computer lock.
- Each of the seven Siri Shortcuts actions: Send Clipboard, Save Copied Files, Connect, Send Files, Show Screen, Play/Pause, and Lock Computer.
- Background/reconnection behavior under iOS 15 limits.
- Restart the iPhone and confirm TwinDesk still launches.

Record any failures here with the action, expected result, actual result, device state, and build number. Siri Shortcut actions are optional if they are outside the intended use; their page should still open without crashing.
