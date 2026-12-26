# Tixyard Instagram bot

It checks daily at 9 AM. New event flyers are made on Mondays (one a week). Holiday greetings are drafted up to 7 days early and post on the day.
When the government announces a Muslim holiday, fix its date in islamic.json and set "confirmed" to true. Add next year's dates each January.
It posts to Instagram only when you allow it.

## Set up (once)
1. Make the Tixyard Instagram a Business or Creator account.
2. At developers.facebook.com, create an app, add Instagram (API with Instagram Login), connect your account and generate a token. Note your Instagram user ID.
3. Create a PUBLIC GitHub repo (branch `main`) and upload these files. Keep the `.github` folder.
4. Repo Settings > Secrets and variables > Actions > New repository secret: `IG_TOKEN` and `IG_USER_ID`. Never put the token in a file.
5. Actions tab > Tixyard Instagram > Run workflow. Leave "publish" unticked and check the flyer.
6. Happy? Run again with "publish" ticked.

## Full auto
Add a repository VARIABLE `AUTO_PUBLISH` = `true`. Events then post with no review.

## Upkeep
- The token lasts 60 days. Refresh it and update `IG_TOKEN` before then.
- GitHub may run the schedule late, and can pause it on a quiet public repo.
- A failed run shows red in the Actions tab.
