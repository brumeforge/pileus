## v0.2.0 (2027-01-02)

### Feat

- **administration**: connect an application by OpenID Connect
- **oidc**: sign people in to applications by OpenID Connect

## v0.1.0 (2027-01-01)

### Feat

- **errors**: say what happened and where to go, as Brume does
- **auth**: choose the language from a menu beside the theme
- **mails**: fade the head of a mail into its page
- **admin**: change the groups of several users at once
- **admin**: choose the people and the applications of a group from its page
- **admin**: show statistics on the sign-ins, the applications and the accounts
- **access**: show the logo that an administrator gives to an application
- **admin**: show key figures on each page, and which applications are used
- **access**: note which applications are used each day
- **admin**: renew or cancel several invitations from their list
- **admin**: show everyone's sign-ins and what looks unusual
- **admin**: search, filter and sort the lists, and close several accounts
- **watch**: say roughly where a sign-in comes from
- **watch**: count the refused attempts and spot unusual sign-ins
- **admin**: choose the level of every group in one table
- **home**: show the latest sign-ins and a few figures
- **menu**: open a menu from the name of the person
- **mails**: give the mails the look of Brume
- **admin**: replace the administration of Django with our own
- rebuild the interface with Brume
- invite people by email or with a link
- **access**: protect applications behind Traefik
- **access**: manage accounts, groups and who can open what
- **auth**: see and close sessions, and report new devices by email
- **auth**: sign in with an authenticator app or a recovery code
- **auth**: sign in with a passkey
- **auth**: choose a new password from a mail
- **auth**: sign in with a password
- **ui**: add the themed, translated and accessible base of every page
- **server**: serve Pileus from a read-only, rootless container
- **config**: read the settings from the environment and refuse unsafe ones
- **accounts**: start the project with a final, never reused username

### Refactor

- **security**: let Brume download the recovery codes
- **admin**: call users the people who have an account
- **admin**: share the period, the charts and the use of the applications
- **admin**: show the link of an invitation as a value to copy
- **home**: use the tiles that Brume has for opening an application
- **theme**: let Brume work out the shades of the accent
