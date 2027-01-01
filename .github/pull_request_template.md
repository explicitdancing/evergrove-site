## Summary (required)
What the change does and why, in two or three sentences. One change per PR.

## Validation (required)
Validation [tested]: <command or check> @ <40-hex sha> -> <result>, <date>, <where>
Not checked: <what and why, or "nothing">

## Root cause (if it fixes a fault)
The evidenced cause and why this change removes it rather than hides it. If the cause is not
established, write "Stopgap:" and link the root-cause item.

## Access impact (if it applies)
Yes or no. If yes: what access changes (keys, tokens, SSH, firewall, users, sudo, secrets,
boot, network ACL). A change of access waits for the owner's review and merge.

## Risk questions (if risky)
1. What can no longer be reached or started if this is wrong, and how is it undone?
2. Which official page says the option does what is assumed? (link)
3. What was not tested, and who tests it, where?

## Rollback (required)
How to undo the change, in one or two lines (revert the PR, restore a backup, redeploy the
previous version).

## Follows the shared standard (`main`)
