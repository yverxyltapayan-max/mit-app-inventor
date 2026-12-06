# Seed admin in Firebase

Database URL: https://campus-locator-e62eb-default-rtdb.firebaseio.com/

The app also auto-seeds on first open if `pass_admin` is missing.

Manual seed (Realtime Database):

```
pass_admin = admin123
role_admin = admin
```

Project bucket in the app: `CampusRoom`

Rooms are stored as a list under tag `rooms`. Each item:

`code|building|floor|type|tip|lat|lng`
