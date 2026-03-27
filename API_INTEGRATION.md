# ForgeForth Africa - Central API Service
## Integration Summary

### Overview
The API service at `/api_service` serves as the central hub for all ForgeForth Africa subsystems. All API calls from any portal (talent, organization, admin, website) must route through this service.

### Integrated Subsystems

| Subsystem | Endpoint | Description |
|-----------|----------|-------------|
| **Authentication** | `/api/v1/auth/` | User registration, login, email verification, password reset |
| **Users** | `/api/v1/users/` | User management and profiles |
| **Profiles** | `/api/v1/profiles/` | Talent profiles, skills, education, experience, certifications |
| **Organizations** | `/api/v1/organizations/` | Companies, organizations, opportunities/jobs |
| **Applications** | `/api/v1/applications/` | Job applications, interviews, saved opportunities |
| **Communications** | `/api/v1/communications/` | Notifications, emails, messages, announcements |
| **Intelligence** | `/api/v1/intelligence/` | Skill extraction, CV parsing, talent scoring |
| **Matching** | `/api/v1/matching/` | Match scores, recommendations, search indexing |
| **Media** | `/api/v1/media/` | File uploads, document processing |
| **Analytics** | `/api/v1/analytics/` | Page views, events, metrics, reports |
| **Administration** | `/api/v1/administration/` | Staff roles, feature flags, audit logs, support tickets |
| **Security** | `/api/v1/security/` | API keys, security events, consent records, blocked IPs |
| **Storage** | `/api/v1/storage/` | Secure file storage, share links |

### Request/Response Signing

All requests to and responses from the API service must be signed for security:

#### Request Signing
```javascript
// Client-side signing
const signature = await FFApi.signRequest(payload, timestamp, nonce);
headers['X-API-Signature'] = signature;
headers['X-API-Timestamp'] = timestamp;
headers['X-API-Nonce'] = nonce;
headers['X-API-Service-ID'] = serviceId;
```

#### Response Verification
```javascript
// Client-side verification
const isValid = await FFApi.verifySignature(response, headers['X-API-Signature']);
if (!isValid) {
    throw new Error('Invalid response signature');
}
```

### Security Policy: ALL Requests Must Be Signed

**No unsigned requests are allowed.** Every API request, including authentication endpoints like `/api/v1/auth/register/` and `/api/v1/auth/login/`, must be signed.

This ensures:
1. Requests originate from authorized services (website, portals) only
2. Attackers cannot call API endpoints directly
3. Request integrity is verified (no tampering)

#### Why Sign Even Register/Login?
- The signing key is held only by our authorized frontends (website, talent portal, org portal)
- Even though the user isn't authenticated yet, the **client application** must be authenticated
- This prevents attackers from directly hitting the API to brute-force credentials or spam registrations

#### Exempt Paths (Non-API Only)
These paths do NOT require signing as they are not API endpoints:
- `/health/` - Health check
- `/api/docs/` - Swagger documentation
- `/api/schema/` - OpenAPI schema
- `/api/redoc/` - ReDoc documentation
- `/admin/` - Django admin
- `/static/` - Static files
- `/media/` - Media files

### Running the API Service

```bash
cd /Users/danielkinyua/Downloads/projects/forgeforth/api_service

# Development
python manage.py runserver 8001

# Production (with gunicorn)
gunicorn config.wsgi:application --bind 0.0.0.0:8001 --workers 4
```

### Environment Variables
Required environment variables in `.env`:
- `SECRET_KEY` - Django secret key
- `DEBUG` - Debug mode (True/False)
- `ALLOWED_HOSTS` - Comma-separated allowed hosts
- `DATABASE_URL` - PostgreSQL connection string
- `SIGNING_KEY` - API request/response signing key
- `EMAIL_*` - Email configuration (SendGrid)
- `JWT_SECRET_KEY` - JWT signing key

### Database Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### API Documentation
- Swagger UI: `/api/docs/`
- ReDoc: `/api/redoc/`
- OpenAPI Schema: `/api/schema/`

### Last Updated
March 23, 2026

