# iOS 15 device test results

## Tested build

- Report date: 2026-11-29
- Device / OS: iPhone 7, iOS 15.8.8, jailbroken with palera1n.
- App version: 3.2.1 in `ios/project.yml`; installed IPA metadata/build number not verified.
- Installed from [GitHub Actions run 45160071350, artifact 14811265125](https://github.com/Sim-MAC/TwinDesk/actions/runs/45160071350/artifacts/14811265125) through TrollStore.

## Confirmed by user

| Check | Result | Notes |
|---|---|---|
| Install and open | Passed | Installed through TrollStore. |
| Pairing and connection | Passed | QR-specific pairing and reconnect after relaunch were not separately described. |
| File sharing | Passed | General file sharing works. |
| Screen sharing | Passed |  |
| AirPlay | Passed |  |
| Clipboard sharing | Passed |  |
| Photos | Passed | Picker route not specified. |
| Remote | Passed |  |
| Safari Share sheet → TwinDesk | Passed | Initially showed “TwinDesk isn’t running”; sharing now works after opening TwinDesk and leaving it running in the background. |

## Known issue

- **More › Shortcuts:** Still crashes when opened, including after removing the page's unnecessary Siri authorization request. The crash cause is unconfirmed without a device crash log. The user accepts this limitation and considers implementation complete for now.

## Not reported as tested

- Discovery and reconnect after closing/relaunching TwinDesk.
- Media controls and computer lock.
- Each of the seven Siri Shortcuts actions: Send Clipboard, Save Copied Files, Connect, Send Files, Show Screen, Play/Pause, and Lock Computer. These are optional for the user's intended use.
- Background/reconnection behavior under iOS 15 limits and app launch after an iPhone restart.
