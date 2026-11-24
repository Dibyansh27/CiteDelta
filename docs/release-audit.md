# Citation impact report

4 answers need attention across 19 tracked claims.

## Review queue

| Answer | Claim | Status |
| --- | --- | --- |
| formatting-faq | prettier-comma | changed |
| runtime-faq | eslint-node | changed |
| runtime-faq | eslint-espree | changed |
| runtime-faq | eslint-globals | missing |
| formatting-faq | prettier-single-line | review |
| plugin-guide | prettier-custom-parser | review |
| editor-integration | api-return | review |
| editor-integration | api-cursor | review |
| editor-integration | api-config-sync | review |

## prettier-comma · changed

Prettier defaults to the es5 trailing-comma setting.

Compared the bound table cell.

**Before** [`prettier/options.md:127`](../examples/releases/before/prettier/options.md#L127)

```text
| Default | CLI Override                                           | API Override                                           |
| ------- | ------------------------------------------------------ | ------------------------------------------------------ |
| `"es5"` | <code>--trailing-comma <es5&#124;none&#124;all></code> | <code>trailingComma: "<es5&#124;none&#124;all>"</code> |
```

**After** [`prettier/options.md:127`](../examples/releases/after/prettier/options.md#L127)

```text
| Default | CLI Override                                           | API Override                                           |
| ------- | ------------------------------------------------------ | ------------------------------------------------------ |
| `"all"` | <code>--trailing-comma <all&#124;es5&#124;none></code> | <code>trailingComma: "<all&#124;es5&#124;none>"</code> |
```

## prettier-indent · stable

Prettier uses two spaces per indentation level by default.

Compared the bound table cell.

**Before** [`prettier/options.md:38`](../examples/releases/before/prettier/options.md#L38)

```text
| Default | CLI Override        | API Override      |
| ------- | ------------------- | ----------------- |
| `2`     | `--tab-width <int>` | `tabWidth: <int>` |
```

**After** [`prettier/options.md:38`](../examples/releases/after/prettier/options.md#L38)

```text
| Default | CLI Override        | API Override      |
| ------- | ------------------- | ----------------- |
| `2`     | `--tab-width <int>` | `tabWidth: <int>` |
```

## prettier-tabs · stable

Tab indentation is disabled by default.

Compared the bound table cell.

**Before** [`prettier/options.md:48`](../examples/releases/before/prettier/options.md#L48)

```text
| Default | CLI Override | API Override      |
| ------- | ------------ | ----------------- |
| `false` | `--use-tabs` | `useTabs: <bool>` |
```

**After** [`prettier/options.md:48`](../examples/releases/after/prettier/options.md#L48)

```text
| Default | CLI Override | API Override      |
| ------- | ------------ | ----------------- |
| `false` | `--use-tabs` | `useTabs: <bool>` |
```

## prettier-semi · stable

The default is to print semicolons.

Compared the bound table cell.

**Before** [`prettier/options.md:65`](../examples/releases/before/prettier/options.md#L65)

```text
| Default | CLI Override | API Override   |
| ------- | ------------ | -------------- |
| `true`  | `--no-semi`  | `semi: <bool>` |
```

**After** [`prettier/options.md:65`](../examples/releases/after/prettier/options.md#L65)

```text
| Default | CLI Override | API Override   |
| ------- | ------------ | -------------- |
| `true`  | `--no-semi`  | `semi: <bool>` |
```

## prettier-jsx · stable

JSX single quotes are disabled by default.

Compared the bound table cell.

**Before** [`prettier/options.md:111`](../examples/releases/before/prettier/options.md#L111)

```text
| Default | CLI Override         | API Override             |
| ------- | -------------------- | ------------------------ |
| `false` | `--jsx-single-quote` | `jsxSingleQuote: <bool>` |
```

**After** [`prettier/options.md:111`](../examples/releases/after/prettier/options.md#L111)

```text
| Default | CLI Override         | API Override             |
| ------- | -------------------- | ------------------------ |
| `false` | `--jsx-single-quote` | `jsxSingleQuote: <bool>` |
```

## prettier-parser · stable

The parser option has no explicit default.

Compared the bound table cell.

**Before** [`prettier/options.md:286`](../examples/releases/before/prettier/options.md#L286)

```text
| Default | CLI Override                                    | API Override                                               |
| ------- | ----------------------------------------------- | ---------------------------------------------------------- |
| None    | `--parser <string>`<br />`--parser ./my-parser` | `parser: "<string>"`<br />`parser: require("./my-parser")` |
```

**After** [`prettier/options.md:284`](../examples/releases/after/prettier/options.md#L284)

```text
| Default | CLI Override        | API Override         |
| ------- | ------------------- | -------------------- |
| None    | `--parser <string>` | `parser: "<string>"` |
```

## eslint-node · changed

ESLint declares the Node.js range ^12.22.0 || ^14.17.0 || >=16.0.0.

The typed JSON value changed.

**Before** [`eslint/package.json#/engines/node`](../examples/releases/before/eslint/package.json)

```text
"^12.22.0 || ^14.17.0 || >=16.0.0"
```

**After** [`eslint/package.json#/engines/node`](../examples/releases/after/eslint/package.json)

```text
"^18.18.0 || ^20.9.0 || >=21.1.0"
```

## eslint-espree · changed

The espree dependency range is ^9.6.1.

The typed JSON value changed.

**Before** [`eslint/package.json#/dependencies/espree`](../examples/releases/before/eslint/package.json)

```text
"^9.6.1"
```

**After** [`eslint/package.json#/dependencies/espree`](../examples/releases/after/eslint/package.json)

```text
"^10.0.1"
```

## eslint-globals · missing

ESLint lists globals as a direct dependency at ^13.19.0.

The bound JSON pointer is absent.

**Before** [`eslint/package.json#/dependencies/globals`](../examples/releases/before/eslint/package.json)

```text
"^13.19.0"
```

## eslint-license · stable

ESLint declares an MIT license.

The typed JSON value matches.

**Before** [`eslint/package.json#/license`](../examples/releases/before/eslint/package.json)

```text
"MIT"
```

**After** [`eslint/package.json#/license`](../examples/releases/after/eslint/package.json)

```text
"MIT"
```

## eslint-entry · stable

The public ESLint entry point is ./lib/api.js.

The typed JSON value matches.

**Before** [`eslint/package.json#/main`](../examples/releases/before/eslint/package.json)

```text
"./lib/api.js"
```

**After** [`eslint/package.json#/main`](../examples/releases/after/eslint/package.json)

```text
"./lib/api.js"
```

## eslint-bin · stable

The eslint executable maps to ./bin/eslint.js.

The typed JSON value matches.

**Before** [`eslint/package.json#/bin/eslint`](../examples/releases/before/eslint/package.json)

```text
"./bin/eslint.js"
```

**After** [`eslint/package.json#/bin/eslint`](../examples/releases/after/eslint/package.json)

```text
"./bin/eslint.js"
```

## eslint-export · stable

The package manifest has an explicit package.json export.

The typed JSON value matches.

**Before** [`eslint/package.json#/exports/.~1package.json`](../examples/releases/before/eslint/package.json)

```text
"./package.json"
```

**After** [`eslint/package.json#/exports/.~1package.json`](../examples/releases/after/eslint/package.json)

```text
"./package.json"
```

## prettier-single-line · review

A single-line array never gets a trailing comma.

Coverage is incomplete or passages disagree.

**Before** [`prettier/options.md:119`](../examples/releases/before/prettier/options.md#L119)

```text
A single-line array, for example, never gets trailing commas.
```

**After** [`prettier/options.md:119`](../examples/releases/after/prettier/options.md#L119)

```text
Print trailing commas wherever possible in multi-line comma-separated syntactic structures. (A single-line array, for example, never gets trailing commas.)
```

**After** [`prettier/options.md:123`](../examples/releases/after/prettier/options.md#L123)

```text
- `"all"` - Trailing commas wherever possible (including [function parameters and calls](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Trailing_commas#Trailing_commas_in_functions)). To run, JavaScript code formatted this way needs an engine that supports ES2017 (Node.js 8+ or a modern browser) or [downlevel compilation](https://babeljs.io/docs/en/index). This also enables trailing commas in type parameters in TypeScript (supported since TypeScript 2.7 released in January 2018).
- `"es5"` - Trailing commas where valid in ES5 (objects, arrays, etc.). No trailing commas in type parameters in TypeScript.
- `"none"` - No trailing commas.
```

**After** [`prettier/options.md:121`](../examples/releases/after/prettier/options.md#L121)

```text
Valid options:
```

**After** [`prettier/options.md:127`](../examples/releases/after/prettier/options.md#L127)

```text
| Default | CLI Override                                           | API Override                                           |
| ------- | ------------------------------------------------------ | ------------------------------------------------------ |
| `"all"` | <code>--trailing-comma <all&#124;es5&#124;none></code> | <code>trailingComma: "<all&#124;es5&#124;none>"</code> |
```

## prettier-custom-parser · review

Prettier supports the custom parser API.

Coverage is incomplete or passages disagree.

**Before** [`prettier/options.md:284`](../examples/releases/before/prettier/options.md#L284)

```text
[Custom parsers](api.md#custom-parser-api) are also supported.
```

**After** [`prettier/options.md:290`](../examples/releases/after/prettier/options.md#L290)

```text
Note: the Custom parser API has been removed in v3.0.0. Use [plugins](plugins.md) instead ([how to migrate](api.md#custom-parser-api)).
```

**After** [`prettier/options.md:284`](../examples/releases/after/prettier/options.md#L284)

```text
| Default | CLI Override        | API Override         |
| ------- | ------------------- | -------------------- |
| None    | `--parser <string>` | `parser: "<string>"` |
```

## api-return · review

The check API returns a Boolean directly.

The verifier could not establish support in the approved baseline.

**Before** [`prettier/api.md:23`](../examples/releases/before/prettier/api.md#L23)

```text
returns a `Boolean`.
```

**After** [`prettier/api.md:23`](../examples/releases/after/prettier/api.md#L23)

```text
`check` checks to see if the file has been formatted with Prettier given those options and returns a `Promise<boolean>`. This is similar to the `--check` or `--list-different` parameter in the CLI and is useful for running Prettier in CI scenarios.
```

## api-cursor · review

The cursorOffset option gives the current cursor position.

The verifier could not establish support in the approved baseline.

**Before** [`prettier/api.md:29`](../examples/releases/before/prettier/api.md#L29)

```text
The `cursorOffset` option should be provided, to specify where the cursor is.
```

**After** [`prettier/api.md:29`](../examples/releases/after/prettier/api.md#L29)

```text
The `cursorOffset` option should be provided, to specify where the cursor is. This option cannot be used with `rangeStart` and `rangeEnd`.
```

**After** [`prettier/api.md:27`](../examples/releases/after/prettier/api.md#L27)

```text
`formatWithCursor` both formats the code, and translates a cursor position from unformatted code to formatted code. This is useful for editor integrations, to prevent the cursor from moving when code is formatted.
```

**After** [`prettier/api.md:31`](../examples/releases/after/prettier/api.md#L31)

````text
```js
await prettier.formatWithCursor(" 1", { cursorOffset: 2, parser: "babel" });
// -> { formatted: '1;\n', cursorOffset: 1 }
```
````

## api-config-sync · review

There is a synchronous variant of resolveConfigFile.

No decisive support or contradiction.

**Before** [`prettier/api.md:80`](../examples/releases/before/prettier/api.md#L80)

```text
Use `prettier.resolveConfigFile.sync([filePath])` if you’d like to use sync version.
```

**After** [`prettier/api.md:62`](../examples/releases/after/prettier/api.md#L62)

```text
`resolveConfigFile` can be used to find the path of the Prettier configuration file that will be used when resolving the config (i.e. when calling `resolveConfig`). A promise is returned which will resolve to:
```

**After** [`prettier/api.md:71`](../examples/releases/after/prettier/api.md#L71)

````text
```js
const configFile = await prettier.resolveConfigFile(filePath);
// you got the path of the configuration file
```
````

**After** [`prettier/api.md:64`](../examples/releases/after/prettier/api.md#L64)

```text
- The path of the configuration file.
- `null`, if no file was found.
```

## api-cache · stable

Clearing the cache is useful for editor integrations.

The cited section is unchanged.

**Before** [`prettier/api.md:84`](../examples/releases/before/prettier/api.md#L84)

```text
Generally this is only needed for editor integrations that know that the file system has changed since the last format took place.
```

**After** [`prettier/api.md:78`](../examples/releases/after/prettier/api.md#L78)

```text
Generally this is only needed for editor integrations that know that the file system has changed since the last format took place.
```
