# TwinDesk for iOS

TwinDesk is an open-source companion app for iPhone and iPad. This fork is maintained as an iOS-only distribution focused on TrollStore.

## Install

Install `TwinDesk.ipa` from the latest [GitHub Release](https://github.com/mshimamura/TwinDesk/releases) with TrollStore. The IPA is unsigned and keeps the `com.twindesk.ios` bundle identifier so TrollStore can update an existing installation in place.

The app checks the latest GitHub Release while it is open. When a newer IPA is available, tap **Download Update**. With TrollStore's URL scheme enabled, TwinDesk hands the release IPA URL to TrollStore for download and installation. If TrollStore is unavailable, the button opens the IPA download in Safari.

TrollStore only works on specific iOS versions and devices. See the [TrollStore project](https://github.com/opa334/TrollStore) for current compatibility and installation instructions.

## Build

Requires macOS, Xcode, XcodeGen, and the command line tools:

```sh
brew install xcodegen xcbeautify
cd ios
./build.sh
```

The unsigned IPA is written to `ios/dist/TwinDesk.ipa`. To publish it, push a `v*` tag or run **Build iOS** in GitHub Actions with a release tag. The workflow uploads `TwinDesk.ipa` to that GitHub Release.

## Project layout

- `ios/` — iOS app, extensions, resources, project definition, and build script.
- `ios-signer/` — iOS signing helper used by the companion signing feature.
- `shared/` — protocol and generated-data sources used by the iOS app and its companion features.
- `web/`, `mac/`, `mac-helper/` — retained shared website and desktop companion components required by features in the iOS app.
- `docs/` — project and feature documentation.

## License

GPL-3.0. See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES).
