# Discord Emoji Store

A centralized collection of custom Discord application emojis with automated uploads through GitHub Actions.

Upload emojis directly to your Discord applications, generate a complete Python `emoji.py` module, and download it as an artifact.

## How It Works

The repository stores your emoji images. GitHub Actions runs the uploader, which communicates with the Discord API.

The process:

1. Add emoji images to the `emojis/` directory.
2. Push your changes to GitHub.
3. Open the Actions tab.
4. Run the **Upload Application Emojis** workflow.
5. Select the Discord application.
6. The uploader checks existing application emojis.
7. New emojis are uploaded to Discord.
8. A complete `emoji.py` is generated for the selected application.
9. Download the generated files from the workflow artifacts.

## Getting Started

### 1. Fork This Repository

1. Open this repository on GitHub.
2. Click **Fork**.
3. Select your GitHub account as the owner.
4. Create your fork.

You can now manage your own emoji collection and Discord applications independently.

### 2. Enable GitHub Actions (Optional)

After forking if Github action is not enabled:

1. Open your fork.
2. Go to the **Actions** tab.
3. Enable GitHub Actions if prompted.
4. Make sure the workflow is available.

### 3. Configure Discord Applications

You need a Discord application and its bot token.

For each application:

- Open the [Discord Developer Portal](https://discord.com/developers/applications).
- Select your application.
- Copy its **Application ID** from General Information.
- Open the Bot section and obtain its bot token.

Your bot token must remain private.

### 4. Add Application Credentials

Open your repository:

**Settings → Secrets and variables → Actions → New repository secret**

Create the following secret:

**Name:**

`DISCORD_APPLICATIONS`

**Value:**

```json
{
  "peikaw_bot": {
    "application_id": "YOUR_APPLICATION_ID",
    "token": "YOUR_BOT_TOKEN"
  },
  "YOUR_BOT_NAME": {
    "application_id": "YOUR_SECOND_APPLICATION_ID",
    "token": "YOUR_SECOND_BOT_TOKEN"
  }
}
```

Replace the example values with your actual credentials.

You can add as many applications as you need.

Each application requires:
- A unique configuration name.
- Its Application ID.
- Its bot token.

Never commit actual bot tokens to this repository.

## Adding Emojis

Place your emoji images inside the `emojis/` directory.

Example:

```text
emojis/
├── general/
│   ├── link.png
│   ├── check.png
│   └── cross.png
├── status/
│   ├── warning.png
│   └── loading.gif
├── social/
│   ├── github.png
│   └── discord.png
└── branding/
    └── superalpha.png
```

You can create your own directories and organize emojis however you want.

### Naming Rules

The image filename becomes the emoji name.

| Filename | Discord Emoji Name | Python Constant |
|---|---|---|
| `link.png` | `link` | `LINK` |
| `check.png` | `check` | `CHECK` |
| `cross.png` | `cross` | `CROSS` |
| `loading.gif` | `loading` | `LOADING` |
| `superalpha.png` | `superalpha` | `SUPERALPHA` |

Requirements:

- Names must contain 2–32 characters.
- Use letters, numbers and underscores.
- Avoid duplicate filenames, even across different directories.
- Supported formats: PNG, JPEG, GIF, WebP and AVIF.
- Maximum image size: 256 KiB.

The uploader scans directories recursively, so nested folders are supported.

## Configuring Application Names

The workflow contains an application selection list.

Open:

`.github/workflows/upload.yml`

Find:

```yaml
options:
  - all
  - peikaw_bot
  - YOUR_BOT_NAME
```

These names must match the keys inside your `DISCORD_APPLICATIONS` secret.

For example, if your secret contains:

```json
{
  "mybot": {
    "application_id": "123456789",
    "token": "YOUR_BOT_TOKEN"
  }
}
```

Change the workflow options to:

```yaml
options:
  - all
  - mybot
```

You can rename `superalpha`, `testbot`, or add more application names.

**Important:** Changing a workflow option does not rename your Discord application. It only changes the configuration key used by the uploader.

The `all` option uploads to every application configured in the JSON secret.

## Running the Workflow

1. Open your repository's **Actions** tab.
2. Select **Upload Application Emojis**.
3. Click **Run workflow**.
4. Select the target application.
5. Choose whether to replace existing emojis.
6. Click **Run workflow**.

### Replacement Option

The replacement option is disabled by default.

| Setting | Behavior |
|---|---|
| Disabled | Existing emojis are skipped. |
| Enabled | Existing emojis with matching names are deleted and uploaded again. |

Replacement is useful when you want to change an emoji image.

**Warning:** Replacing an emoji generates a new Discord emoji ID. Existing references to its previous ID will no longer work.

Emojis that are not present in the repository are not automatically deleted.

## Downloading Generated Modules

After the workflow finishes:

1. Open the completed workflow run.
2. Scroll down to the **Artifacts** section.
3. Download `emoji-store-output`.
4. Extract the ZIP file.

The generated structure looks like:

```text
emoji-store-output/
├── superalpha/
│   └── emoji.py
├── testbot/
│   └── emoji.py
└── anotherbot/
    └── emoji.py
```

Each application gets its own Python module because Discord emoji IDs are different between applications.

The generated files are downloadable artifacts only. They are never automatically committed to your repository.

Artifacts are retained for 30 days by default.

## Using emoji.py

Copy the generated `emoji.py` into your Discord bot project.

Example:

```text
your-bot/
├── bot/
│   ├── cogs/
│   └── emojis/
│       └── emoji.py
└── main.py
```

You can then import it:

```python
from bot.emojis import emoji

await ctx.send(emoji.CHECK)
```

Or:

```python
import emoji

print(emoji.LINK)
print(emoji.CHECK)
print(emoji.CROSS)
```

The generated constants contain Discord emoji markup:

```python
LINK = "<:link:123456789012345678>"
CHECK = "<:check:123456789012345679>"
LOADING = "<a:loading:123456789012345680>"
```

## Important Notes

- Application emojis belong to individual Discord applications.
- Each application has its own emoji collection and IDs.
- The bot token must belong to the corresponding application.
- Do not expose your bot tokens.
- Existing emojis are matched by name.
- The uploader does not automatically delete emojis removed from the repository.
- Replacing an emoji changes its ID.
- Generated Python modules are provided as downloadable artifacts.
- GitHub Actions must be enabled in your fork.

## Troubleshooting

### Invalid Application or Authentication Error

Check:
- Application ID.
- Bot token.
- JSON formatting in the repository secret.

### Emoji Upload Failed

Check:
- Image size.
- Filename validity.
- Supported image format.
- Application emoji limits.
- Discord API error in the Actions logs.

### Application Not Appearing in Workflow

Check that:
- The application exists in `DISCORD_APPLICATIONS`.
- Its name is included in the workflow's `options` list.
- The names match exactly.

### Artifact Not Found

Check whether the workflow completed successfully and whether the artifact upload step ran.

## License

This project is licensed under the MIT License.

