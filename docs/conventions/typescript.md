# TypeScript conventions

These rules come from the shared engineering standard, adapted to this dashboard (React 19, Vite, react-router, TanStack Query, Vitest, Biome). They apply to every `.ts` and `.tsx` file in `web/`, scripts included. Read the whole file before writing code and again before calling the work done; the rule most often missed on the second pass is **no plain strings**.

## Component signature

```tsx
const LivePage: FC = (): ReactElement => { ... };

export const TruckCard: FC<TTruckCardProps> = (props): ReactElement =>
	props.truck === null ? <FleetCard state={props.state} /> : <TruckDetail truck={props.truck} ... />;
```

- The const carries `FC`, or `FC<TProps>` when the component takes props, and the return type `ReactElement` is written out
- Props are never destructured in the parameter list; they are read as `props.x`
- One component per file. A page keeps its private pieces beside it in `_components/`, `_hooks/` and `_utils/`

## Arrow functions only

Every function is an arrow function assigned to a `const`: components, hooks, helpers and scripts. The `function` keyword is not used.

## No plain strings

- **User-facing copy** (labels, status text, error messages, empty states, button text) lives in `web/src/messages/<feature>/message.ts` as one `SCREAMING_SNAKE` object declared `as const`. Components and hooks import the constant; they never contain the sentence
- **Domain keys and enum-like values** (activities, decision kinds, policies, KPI keys, routes, API paths, query keys, search parameters) live in `web/src/shared/` as `as const` objects with the union type derived from them, and every call site references the constant, `match(...).with(...)` arms included
- **Exempt**: CSS module class names and SVG attribute syntax
- A placeholder for an empty value is `NOT_SET` (`"-"`) from `web/src/lib/format.ts`

## Page state

A page hook returns a discriminated union keyed by `VIEW` (`web/src/shared/view.ts`): `{ view: READY, ... }` with the loaded data, `{ view: ERROR, error, retry }` or `{ view: LOADING }`. The page renders it with `match(state).with({ view: VIEW.READY }, ...)...exhaustive()`, so the ready branch receives data that is already narrowed and no `if` chain decides what to show.

## File size

200 lines at most per file, stylesheets included. Split by responsibility (one component, one hook, one module per concern), not by chopping a file in half.

## Logic apart from UI

Components render and nothing else. Data fetching, mutations, derived state and business logic live in a hook (`_hooks/use-*.ts`) or a plain module (`_utils/*.ts`, `web/src/lib/`), never inline in JSX.

## No comments

Code has to read clearly enough that a comment adds nothing: rename, extract or restructure instead. A genuine external constraint belongs in the pull request description or the docs.

## Naming

- `T` for every `type` alias, object shapes included: `TTruckCardProps`, `TSensorReport`
- `I` only for a literal `interface`, which this app does not need
- `E` for enums and error classes: `EApiError`

No inline object types on parameters: an input shape is a named type, and API shapes come from `web/src/shared/types/`, which mirror the API responses.

## Conditionals and collections

- `ts-pattern` replaces `if`/`else` chains, `switch` and nested ternaries; use `.exhaustive()` unless a fallback is intentional. A plain ternary for one true/false branch and a single guard `if` are fine
- `@mobily/ts-belt` (`A`, `D`) replaces native array and object methods (`A.map`, `A.filter`, `A.find`, `D.values`, `D.mapWithKey`). Native syntax is fine where ts-belt has no equivalent: literals, spread, destructuring. A Node script loads ts-belt through `createRequire`, because its ES build uses directory imports that Node cannot resolve

## Explicit return types

Every function, arrow function and method declares its return type, tests included (`(): void =>` for `describe` and `it` callbacks).

## Logging and errors

- Log through `web/src/lib/logger.ts` with an event name from `LOG_EVENT` and fields, never `console` directly. Lines are JSON with the service and the version, and values under sensitive keys, e-mail addresses, phone numbers, bearer tokens and operator names are masked
- API failures are `EApiError` values with a stable `code` and the server's `request_id`. Show the copy for the code from `ERROR_MESSAGE` and, for a server error, the request id as the reference. Never show an exception message verbatim

## Formatting and lint

Biome formats and lints everything under `web/src`, `web/scripts` and `web/vite.config.ts` (tabs, double quotes, line width 110). `npm run lint:web` runs it and `npm run typecheck` runs the strict `tsc` checks for the app and the Node tooling.

## No em dashes

The em dash (U+2014) and the en dash (U+2013) are not used anywhere: not in code, copy, comments, tests or fixtures, and no lookalike glyph stands in for them.
