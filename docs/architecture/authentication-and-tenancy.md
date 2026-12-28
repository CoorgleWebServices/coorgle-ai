# Authentication and multi-tenancy foundation

## Implemented
- Email/password registration and login.
- Passwords hashed with scrypt; plaintext passwords are never persisted.
- Opaque random bearer tokens; only SHA-256 token hashes are stored.
- Seven-day default sessions, configurable with COORGLE_SESSION_TTL_SECONDS.
- Logout revokes the current session.
- First registration creates an organisation, a General workspace, and owner/admin memberships.
- Organisation and workspace listing/creation enforce membership and manager roles.
- UUID string IDs and UTC Unix-second timestamps for database portability.

## API
- POST /api/v1/auth/register
- POST /api/v1/auth/login
- GET /api/v1/auth/me
- POST /api/v1/auth/logout
- GET /api/v1/organizations
- POST /api/v1/organizations
- GET /api/v1/organizations/{organization_id}/workspaces
- POST /api/v1/organizations/{organization_id}/workspaces

Send the returned token as an Authorization: Bearer header.

## Database setup
Set DATABASE_URL to a SQLAlchemy URL:
- SQLite: sqlite:///./coorgle.db (local development only)
- MySQL/MariaDB: mysql+pymysql://USER:PASSWORD@HOST/DATABASE
- PostgreSQL: postgresql+psycopg://USER:PASSWORD@HOST/DATABASE

The persistence layer uses SQLAlchemy types intended for both database families.
Install the matching database driver. Schema migration tooling is the next step;
do not rely on automatic create_all in production.

## Remaining security work before public production use
Add email verification, password reset, login throttling, session/device
management, secure browser cookies and CSRF protection, MFA, audit events,
invitations, organisation member administration, migrations and backups.
Use HTTPS only and keep DATABASE_URL outside source control.
