### Discord Emoji Store

A centralized collection of custom Discord application emojis with automated uploads through GitHub Actions.

Upload emoji images to multiple Discord applications, automatically generate complete Python `emoji.py` modules, and download them as GitHub Actions artifacts.

No local Python environment or manual Discord API requests are required. GitHub Actions handles the uploading and module generation.

### How It Works

This repository stores your emoji images. A GitHub Actions workflow uploads them to your Discord applications using the Discord API.

The process:

* Fork this repository.

* Configure your Discord application credentials using GitHub Secrets.

* Add your emoji images to the `emojis/` directory.

* Push your changes to GitHub.

* Open the Actions tab and run Upload Application Emojis.

* Select one application or all configured applications.

* Choose how existing emojis should be handled.

* The uploader processes your images and retrieves the complete emoji collection from Discord.

* Download the generated Python modules from the workflow artifacts.

Each Discord application gets its own `emoji.py` because application emoji IDs are different between applications.

### Getting Started

### 1\. Fork This Repository

* Open this repository on GitHub.

* Click Fork.

* Select your GitHub account as the owner.

* Create your fork.

You now have your own copy of the emoji store. Changes to your fork do not modify the original repository.

### 2\. Enable GitHub Actions

GitHub Actions runs the uploader.

After forking:

* Open your fork.

* Go to the Actions tab.

* Enable GitHub Actions if GitHub asks you to.

* Make sure the Upload Application Emojis workflow is available.

You do not need to configure a separate server or hosting service.

### 3\. Create a Discord Application

You need a Discord application and its bot token for each application where you want to upload emojis.

For each application:

* Open the [Discord Developer Portal](https://discord.com/developers/applications?utm_source=chatgpt.com).

* Select an existing application or create a new one.

* Open General Information.

* Copy the Application ID.

* Open the Bot section.

* Create a bot if one does not already exist.

* Obtain its bot token.

You need both the Application ID and the corresponding bot token.

Security: Never publish your bot token, put it in your source code, or commit it to the repository. Use GitHub Secrets instead.

### 4\. Configure Application Credentials

GitHub Secrets securely store the credentials used by the workflow.

In your fork, navigate to:

Settings → Secrets and variables → Actions → New repository secret

Create a repository secret with the following name:

`DISCORD_APPLICATIONS`

Set its value to a JSON object containing your applications:

```json
{
  "superalpha": {
    "application_id": "YOUR_APPLICATION_ID",
    "token": "YOUR_BOT_TOKEN"
  },
  "peikaw": {
    "application_id": "YOUR_SECOND_APPLICATION_ID",
    "token": "YOUR_SECOND_BOT_TOKEN"
  },
  "mybot": {
    "application_id": "YOUR_THIRD_APPLICATION_ID",
    "token": "YOUR_THIRD_BOT_TOKEN"
  }
}
```

Replace the example values with your actual credentials.

Understanding the configuration:

| Field          | Description                         |
| -------------- | ----------------------------------- |
| superalpha     | Your application configuration name |
| application_id | The Discord application's ID        |
| token          | The corresponding bot token         |

You can configure as many applications as you need.

Each application must have:

* A unique configuration name.

* Its own Application ID.

* Its corresponding bot token.

The configuration name is used to identify the application in the workflow. It does not have to match the Discord application's actual name.

Important: The JSON must be valid. Do not add comments or trailing commas.

### Adding Emojis

### 1\. Add Your Images

Place your emoji images inside the repository's `emojis/` directory.

For example:

```text
emojis/
├── general/
│   ├── link.png
│   ├── check.png
│   └── cross.png
├── status/
│   ├── warning.png
│   ├── success.png
│   └── loading.gif
├── social/
│   ├── github.png
│   └── discord.png
└── branding/
    ├── superalpha.png
    └── peikaw.png
```

You can create as many subdirectories as you want.

The uploader scans the `emojis/` directory recursively, so you do not need to put every image directly inside the root folder.

### 2\. Emoji Naming Rules

The image filename determines the Discord emoji name.

The uploader also converts the name into an uppercase Python constant.

For example:

| Image filename | Discord emoji name | Python constant |
| -------------- | ------------------ | --------------- |
| link.png       | link               | LINK            |
| check.png      | check              | CHECK           |
| cross.png      | cross              | CROSS           |
| loading.gif    | loading            | LOADING         |
| superalpha.png | superalpha         | SUPERALPHA      |

The file extension is not included in the Discord emoji name.

### 3\. Supported Image Formats

The uploader supports:

* PNG

* JPEG

* GIF

* WebP

* AVIF

Image requirements:

| Requirement         | Limit                            |
| ------------------- | -------------------------------- |
| Minimum name length | 2 characters                     |
| Maximum name length | 32 characters                    |
| Allowed characters  | Letters, numbers and underscores |
| Maximum image size  | 256 KiB                          |

Examples of valid filenames:

```text
link.png
loading.gif
super_alpha.png
emoji123.webp
```

Examples of invalid filenames:

```text
a.png
my-emoji.png
my emoji.png
emoji!.png
```

Important:

* Duplicate emoji names are not allowed, even if the images are in different folders.

* Filenames are converted to lowercase for Discord emoji names.

* The uploader validates filenames and image sizes before uploading.

* Renaming an image changes the emoji name the uploader looks for.

### Configuring Application Names

The application selection list is defined in the GitHub Actions workflow.

Open:

`.github/workflows/upload.yml`

Find the following section:

```yaml
options:
  - all
  - superalpha
  - peikaw
  - YOUR_BOT_NAME
```

These options must match the configuration keys inside your `DISCORD_APPLICATIONS` secret.

For example, if your secret contains:

```json
{
  "mybot": {
    "application_id": "123456789",
    "token": "YOUR_BOT_TOKEN"
  }
}
```

Your workflow options should contain:

```yaml
options:
  - all
  - mybot
```

You can remove the example application names, rename them, or add more.

Understanding the options:

| Option     | Description                                                 |
| ---------- | ----------------------------------------------------------- |
| all        | Upload to every application configured in the secret.       |
| superalpha | Upload only to the application configured under superalpha. |
| peikaw     | Upload only to the application configured under peikaw.     |

The `all` option is a special option handled by the uploader. Do not add an `all` application to your JSON configuration.

Important: Changing a workflow option does not rename your Discord application. It only changes the configuration key used by the uploader.

### Running the Workflow

Once your credentials and emoji images are configured:

* Push your changes to GitHub.

* Open your repository's Actions tab.

* Select Upload Application Emojis.

* Click Run workflow.

* Select your target application.

* Configure the replacement options.

* Click Run workflow to start uploading.

The workflow runs automatically on GitHub's servers.

### Workflow Inputs

The workflow provides three inputs.

1\. Target

Select which Discord application receives the emojis.

| Selection              | Behavior                                             |
| ---------------------- | ---------------------------------------------------- |
| all                    | Processes every application in DISCORD_APPLICATIONS. |
| Individual application | Processes only the selected application.             |

2\. Replace existing emojis

Controls what happens when an emoji with the same name already exists.

| Setting  | Behavior                                                 |
| -------- | -------------------------------------------------------- |
| Disabled | Existing matching emojis are skipped.                    |
| Enabled  | Existing matching emojis are deleted and uploaded again. |

For example, suppose your application already has:

```text
link
check
cross
```

And your repository contains:

```text
link.png
check.png
loading.gif
```

With replacement disabled:

* `link` is skipped.

* `check` is skipped.

* `loading` is uploaded.

With replacement enabled:

* `link` is deleted and recreated.

* `check` is deleted and recreated.

* `loading` is uploaded.

3\. Delete all existing emojis

This option deletes every emoji currently registered to the selected Discord application before uploading the repository's images.

| Setting  | Behavior                                                      |
| -------- | ------------------------------------------------------------- |
| Disabled | Existing emojis are kept, subject to the replacement setting. |
| Enabled  | All existing application emojis are deleted before uploading. |

For example, suppose the application contains:

```text
link
check
cross
old_logo
```

And your repository contains:

```text
link.png
loading.gif
```

With Delete all enabled:

* `link` is deleted.

* `check` is deleted.

* `cross` is deleted.

* `old_logo` is deleted.

* `link` is uploaded again.

* `loading` is uploaded.

This is useful when you want to completely synchronize an application's emoji collection with the images in your repository.

Important warnings:

* Delete all affects every existing application emoji, not just emojis matching your filenames.

* Emojis removed from Discord receive new IDs when uploaded again.

* Existing messages, embeds and bot code using deleted emoji IDs may no longer display those emojis.

* If both replacement options are enabled, Delete all takes priority.

* If an upload fails after deletion, the deleted emojis are not automatically restored.

* Deleting emojis is permanent.

Use Delete all carefully.

### Downloading Generated Modules

After the workflow completes:

* Open the completed workflow run.

* Scroll down to the Artifacts section.

* Download `emoji-store-output`.

* Extract the downloaded ZIP file.

The workflow generates a complete `emoji.py` module for each successfully processed application.

### Running the Workflow for One Application

When you select one application, the generated artifact contains:

```text
emoji-store-output/
├── emoji.py
└── superalpha/
    └── emoji.py
```

Both files contain the complete emoji collection of the selected application.

* `emoji.py` is a convenient root-level copy.

* `superalpha/emoji.py` is the application-specific module.

### Running the Workflow for All Applications

When you select `all`, the generated artifact contains separate modules:

```text
emoji-store-output/
├── superalpha/
│   └── emoji.py
├── peikaw/
│   └── emoji.py
└── mybot/
    └── emoji.py
```

There is no root-level `emoji.py` when processing multiple applications because each application has different emoji IDs.

Why separate modules?

Discord application emojis are scoped to individual applications. The same emoji name can have different IDs in different applications.

For example:

```python
# SuperAlpha application
LINK = "<:link:123456789012345678>"

# PeiKaw application
LINK = "<:link:987654321098765432>"
```

Always use the module generated for the application your bot uses.

### Generated Files Are Not Committed

The generated Python files are provided as GitHub Actions artifacts only.

The workflow does not:

* Commit generated modules to your repository.

* Modify your source emoji images.

* Automatically modify your Discord bot's source code.

You must download the artifact and copy the generated module into your bot project.

Artifacts are retained for 30 days by default.

### Using `emoji.py`

After downloading the generated module, copy it into your Discord bot project.

For example:

```text
your-bot/
├── bot/
│   ├── cogs/
│   └── emojis/
│       └── emoji.py
└── main.py
```

You can import the generated constants:

```python
from bot.emojis.emoji import LINK, CHECK, LOADING

await ctx.send(f"{CHECK} Everything is working!")
```

Alternatively, if you put `emoji.py` directly in your project:

```text
your-bot/
├── emoji.py
└── main.py
```

You can import it directly:

```python
import emoji

await ctx.send(emoji.LINK)
await ctx.send(emoji.CHECK)
```

### Understanding Generated Constants

The generated module contains Discord emoji markup.

Static emojis use:

```python
LINK = "<:link:123456789012345678>"
```

Animated emojis use:

```python
LOADING = "<a:loading:123456789012345680>"
```

You can use these strings directly with `discord.py`:

```python
await ctx.send(f"{emoji.LOADING} Loading...")
```

You can also convert them into `discord.PartialEmoji` objects:

```python
import discord
import emoji

loading = discord.PartialEmoji.from_str(emoji.LOADING)

await ctx.send(f"{loading} Loading...")
```

The generated module contains all emojis currently registered to the selected application, including previously existing emojis and newly uploaded emojis.

### Upload Report

Every workflow run generates an upload report in the GitHub Actions run summary.

The report contains information for each processed application.

### Upload Statistics

The report includes:

| Information | Description                                           |
| ----------- | ----------------------------------------------------- |
| Uploaded    | Number of newly uploaded emojis.                      |
| Skipped     | Number of existing matching emojis skipped.           |
| Deleted     | Number of emojis deleted during the operation.        |
| Total       | Total emojis currently registered to the application. |
| Generated   | Location of the generated Python module.              |

### Newly Uploaded Emojis

The report contains a Python code block listing newly uploaded emoji constants.

For example:

```python
LINK = "<:link:123456789012345678>"
CHECK = "<:check:123456789012345679>"
```

### Complete Application Emoji Collection

The report also includes a separate code block containing the entire current emoji collection.

This includes:

* Emojis uploaded during the current workflow.

* Existing emojis that were skipped.

* Existing emojis that were not part of the repository.

* Recreated emojis with their new IDs.

You can copy the complete collection directly from the report without downloading the artifact.

### Deleted Emojis and Errors

The report also lists deleted emoji names and any errors encountered during uploading.

If an individual emoji fails to upload, the uploader continues processing the remaining images and includes the failure in the report.

If an application encounters a fatal error, its module may not be generated.

### Important Notes

* This repository manages Discord application emojis, not server emojis.

* Application emojis belong to individual Discord applications.

* Each application has its own emoji collection and emoji IDs.

* The bot token must belong to the corresponding application.

* Existing emojis are matched by name.

* The uploader does not automatically delete emojis removed from the repository.

* Replacement deletes and recreates matching emojis.

* Delete all removes every existing application emoji before uploading.

* Deleting and recreating emojis changes their IDs.

* Generated Python modules contain the complete current emoji collection.

* Generated modules are downloadable artifacts, not automatically committed files.

* GitHub Actions must be enabled in your fork.

### Troubleshooting

### Invalid Application or Authentication Error

If the workflow reports an authentication or application error, check:

* The Application ID is correct.

* The bot token is correct.

* The token belongs to the selected application.

* The `DISCORD_APPLICATIONS` JSON is valid.

* The configuration key matches the workflow option.

### Application Not Appearing in Workflow

Check that:

* The application exists in your `DISCORD_APPLICATIONS` secret.

* Its configuration name is included in `.github/workflows/upload.yml`.

* The names match exactly.

* You have committed and pushed the workflow changes.

### Emoji Upload Failed

Check the following:

* The image uses a supported format.

* The image is no larger than 256 KiB.

* The filename follows the naming rules.

* There are no duplicate emoji names.

* The application has available emoji capacity.

* The bot token has access to the application.

Open the workflow logs for the specific Discord API error.

### Invalid Emoji Filename

Make sure filenames:

* Contain 2–32 characters.

* Use only letters, numbers and underscores.

* Do not duplicate another image's filename.

Remember that filenames in different directories must also be unique.

### Artifact Not Found

Check whether:

* The workflow completed successfully.

* The upload step generated the Python modules.

* The artifact upload step ran successfully.

If the workflow failed, inspect its logs and upload report.

### Some Emojis Were Not Uploaded

The uploader skips existing emojis with matching names when replacement is disabled.

If you want to update those images, enable Replace existing emojis.

If you want to remove every existing application emoji before uploading the repository's collection, enable Delete all existing emojis instead.

### License

This project is licensed under the MIT License.
