# Risk questions for a diff

Answer them from the diff and the affected call paths. Note place, effect and evidence for each hit.

**Every change**

- Was a check, policy, error path or test removed or relaxed? Which input, role or state gets through now that did not before?
- Who else calls the changed shared code? Which roles, tenants, data and screens does that reach?
- Which changed path has no test? For a bug fix: did the test fail before the fix?
- What happens on a retry, a double click or two requests at once? Check the stored result, not only the response.

**Database and access**

- Does a function run with its owner's rights without a fixed search path? Who may call it?
- Does a rewritten view still respect the caller's permissions?
- Is a service key reachable from the client, including the built bundle?
- Does the currently deployed version keep working while the migration runs?

**Server functions and webhooks**

- Is identity and tenant checked before every side effect, also for missing, expired and foreign tokens?
- Is a repeated webhook handled once?

**Mobile and installed clients**

- Can new web or server code meet an older installed app? What happens there if a native feature is missing?
- Is the feature really in the built package, or only in the local test?
