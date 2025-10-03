# Business Advisory Frontend (Angular)

## Development

```bash
npm install
npm start
```

- Angular app: http://localhost:4200
- API base: configured in `src/environments/environment.ts`

## Endpoints
- POST `/api/token/` — login `{ email, password }`
- POST `/api/register/` — create account
- POST `/api/ask-advice/` — ask advice `{ question, onboarding_id? }`

## Routes
- `/advice`
- `/login`
- `/register`

## Build
```bash
npm run build
```