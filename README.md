# Mobile Automation Demo (Appium + Python)

A starter project for automated UI tests of an **installed mobile app** on
**Android** and **iOS**, using [Appium](https://appium.io) and `pytest`.
You don't need the app's source code: Appium drives the app the way a person
does (tap, type, swipe, read the screen).

Out of the box, the tests target the phone's **Settings** app, since every
device has it. Once that works, point the tests at your app (see
[Use your own app](#use-your-own-app)).

```
mobile-automation-demo/
├── conftest.py          # starts/stops the Appium session, picks Android or iOS
├── config.py            # reads settings from .env / environment variables
├── pages/
│   └── base_page.py     # helpers: find, tap, type, swipe, wait, screenshot
├── tests/
│   ├── test_smoke.py    # app launches, is in foreground, screenshot + page source
│   └── test_example_flow.py  # template for a real flow in your app (skipped by default)
├── .env.example         # copy to .env and fill in
├── requirements.txt
└── pytest.ini
```

---

## 1. Install the tools (once)

You need **Node.js 18+** and **Python 3.10+**.

```bash
# Appium server + drivers
npm install -g appium
appium driver install uiautomator2   # Android
appium driver install xcuitest       # iOS (Mac only)
appium driver doctor uiautomator2    # checks your Android setup
appium driver doctor xcuitest        # checks your iOS setup

# Python side
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Also install **[Appium Inspector](https://github.com/appium/appium-inspector/releases)**.
It shows every element on the screen with its id, so you know what to tap.

## 2. Android setup

Works on Mac, Windows or Linux.

1. Install **Android Studio** (it brings the Android SDK and `adb`), and set
   `ANDROID_HOME` to the SDK folder.
2. On the phone: *Settings → About phone →* tap **Build number** 7 times, then
   *Developer options →* turn on **USB debugging**.
3. Plug in the phone, accept the "Allow USB debugging" prompt, and check:
   ```bash
   adb devices        # your phone should be listed as "device"
   ```
4. Find the package and activity of the app you want to test. Open the app on
   the phone, then run:
   ```bash
   adb shell dumpsys window | grep -E "mCurrentFocus|mFocusedApp"
   # e.g. com.example.app/com.example.app.MainActivity
   ```

An Android emulator from Android Studio works too, if the app is installed on it.

## 3. iOS setup

Needs a **Mac with Xcode** and a **real iPhone/iPad**. The iOS Simulator can't
run App Store apps, so use a real device for someone else's app.

1. Install **Xcode** from the App Store, open it once, and sign in with your
   Apple ID (*Xcode → Settings → Accounts*). A free Apple ID is enough.
2. Plug in the iPhone, tap **Trust This Computer**, and turn on
   *Settings → Privacy & Security →* **Developer Mode** (the phone restarts).
3. Get the device UDID:
   ```bash
   xcrun xctrace list devices
   ```
4. Appium installs a helper app, **WebDriverAgent**, on the phone, and it must
   be signed with your Apple team. Put your Team ID (Xcode → Settings →
   Accounts → your team) in `.env` as `IOS_TEAM_ID`. The first time it runs,
   go to *Settings → General → VPN & Device Management* on the phone and
   **trust** your developer certificate.
5. Find the app's bundle id. In Appium Inspector, start a session with no app,
   open the app by hand, then look at `bundleId` in the "active app info". Or
   run `ideviceinstaller -l` (from `brew install libimobiledevice`).

Most iOS problems come from signing or device trust, not from the test code.
`appium driver doctor xcuitest` and the
[XCUITest real device guide](https://appium.github.io/appium-xcuitest-driver/latest/preparation/real-device-config/)
help.

## 4. Run the tests

In one terminal start the server:

```bash
appium
```

In another:

```bash
pytest --platform android      # or: pytest --platform ios
```

Screenshots and the screen XML are saved to `artifacts/`. When a test fails, a
screenshot is saved automatically.

## Use your own app

1. In `.env`, set the app's id:
   - Android: `ANDROID_APP_PACKAGE` and `ANDROID_APP_ACTIVITY`
   - iOS: `IOS_BUNDLE_ID`
2. Open the app in **Appium Inspector** and note the ids of the buttons and
   fields in your flow. Prefer, in order: accessibility id → resource-id /
   name → XPath (slowest and most fragile).
3. Edit `tests/test_example_flow.py`, fill in those ids, and delete the
   `@pytest.mark.skip` line.

## Good to know

- Keep tests short and independent. Each test starts a fresh session.
- When the app ships an update that changes its screens, the ids in the tests
  may need updating.
- Check the app's terms of service. Some apps forbid automation, and some
  (banking, games with anti-cheat) detect it and block it.
