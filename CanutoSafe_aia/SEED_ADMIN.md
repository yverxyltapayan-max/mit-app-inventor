# CanutoSafe admin seed

The login screen writes the admin account every time it opens.

- Username: `admin`
- Password: `admin123`

Normal users cannot register that username. They tap Create account, then login.

Firebase bucket: `CanutoSafe`  
Database: `https://aichatbot-aba0d-default-rtdb.firebaseio.com/`

Registration requires 3 emergency numbers. They are stored together under `phone_<username>`. SOS sends the same help text to each of those numbers.

When the user taps **Allow location and SMS**, a popup asks them to enable location and SMS. If they tap Allow, the phone shows its own Allow dialogs. The user does not open Settings. SOS then sends the text by itself with SendMessageDirect, once per saved number. Direct send works in the installed APK. The Companion often cannot send it. The message is:

`Need help. This is my location: https://maps.google.com/?q=LAT,LNG`

The location is the phone's last GPS fix, read before the text is sent. No SMS API is used. The phone needs a SIM with text load.

The admin dashboard reads the shared `alerts` list. A new SOS shows up while that screen is open.
