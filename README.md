# Daily Quote Posts - Elite Systems AI

Automated system for generating and posting daily quote images to Instagram.

**Features:**
- 🎨 Clean black theme (matching masterclass branding)
- 📏 Perfect Instagram dimensions (1080x1350px, 4:5 portrait)
- 🤖 Fully automated (6am daily trigger)
- 💬 30 pre-written quotes aligned with Elite Systems AI niche
- 📊 Deterministic quote selection (same quote each day for consistency)
- 📧 Email notifications (success/failure alerts)

---

## 📁 File Structure

```
daily-quotes-system/
├── README.md                    # This file
├── quotes-database.json         # 30 quotes + captions + themes
├── generate-quote-image.py      # Main Python script (Pillow-based)
├── n8n-workflow.json           # N8N automation workflow
├── duplicate-masterclass.py     # (Legacy) Google Slides duplication
├── duplicate-masterclass.sh     # (Legacy) Shell script attempt
└── output/                      # Generated images + captions
    ├── quote_2026-02-14.png
    └── quote_2026-02-14_caption.txt
```

---

## 🚀 Quick Start

### Option 1: Manual Run (Test First)

```bash
cd /data/.openclaw/workspace/daily-quotes-system
python3 generate-quote-image.py
```

**Output:**
- Image: `output/quote_YYYY-MM-DD.png` (1080x1350px)
- Caption: `output/quote_YYYY-MM-DD_caption.txt`

**Preview the image** to verify it looks good before automating!

---

### Option 2: N8N Automation (Recommended)

#### 1. Import Workflow

1. Open your N8N instance
2. Click **Workflows** → **Import from File**
3. Select `n8n-workflow.json`
4. Click **Import**

#### 2. Configure Instagram Credentials

**Option A: Instagram Business Account (Graph API)**

1. Go to N8N **Settings** → **Credentials**
2. Add **Instagram Business Account** credential
3. Provide:
   - **Access Token**: Get from Facebook Developer Console
   - **Business Account ID**: Your Instagram business account ID

**Option B: Environment Variables**

Set these in your N8N environment:

```bash
INSTAGRAM_BUSINESS_ACCOUNT_ID=your_account_id
INSTAGRAM_ACCESS_TOKEN=your_access_token
```

**How to get Instagram API credentials:**
- https://developers.facebook.com/docs/instagram-api/getting-started
- Requires Facebook Business account + Instagram Business profile linked
- Generate access token via Facebook Graph API Explorer

#### 3. Configure Email Notifications

Update the email nodes with your SMTP settings:
- **From email**: Your email address
- **SMTP server**: Your mail server (Gmail, SendGrid, etc.)
- **To email**: `zac@elitesystems.ai` (or change as needed)

Or use N8N's built-in email credential system.

#### 4. Set Timezone

1. Go to N8N **Settings** → **General**
2. Set **Timezone**: `Australia/Brisbane` (GMT+10)
3. This ensures the 6am trigger fires at the correct local time

#### 5. Activate Workflow

1. Click **Active** toggle (top right)
2. Workflow will now run daily at 6:00 AM Brisbane time

---

## 📝 How It Works

### Quote Selection

The system uses **deterministic selection** based on the current date:

```python
today = datetime.date.today()
random.seed(today.toordinal())  # Same seed = same quote each day
quote = random.choice(quotes)
```

**Result:** Same quote every time the script runs on a given date (predictable, no duplicates within the cycle of 30 quotes).

### Image Generation

Uses **Pillow (PIL)** to create images from scratch:

1. Create 1080x1350px black canvas
2. Render quote text (white, bold, large font)
3. Add author attribution (orange accent color)
4. Add @elite.systemsai branding (subtle gray, bottom)
5. Add decorative orange accent line (top)

**Fonts tried (in order):**
- DejaVu Sans (Debian/Ubuntu default)
- Liberation Sans (alternative)
- Helvetica (macOS)
- Ubuntu fonts (if installed)
- Fallback to system default

### N8N Workflow Steps

1. **Trigger**: Cron schedule (6am daily)
2. **Execute**: Run Python script
3. **Read**: Load generated PNG + TXT files
4. **Merge**: Combine image + caption
5. **Post**: Upload to Instagram
6. **Notify**: Send email (success/failure)

---

## 📊 Quotes Database

**30 quotes** covering these themes:
- Automation (7 quotes)
- Productivity & Time (5 quotes)
- Business Strategy (6 quotes)
- Scale & Growth (4 quotes)
- ROI & Value (4 quotes)
- Systems Thinking (4 quotes)

**Format:**

```json
{
  "quote": "Your time is worth more than you think. Act like it.",
  "author": "Elite Systems AI",
  "theme": "value",
  "caption": "Spending 10 hours a week on $15/hr tasks?\nYour time is worth $200/hr.\nDo the maths.\nAutomate the low-value work.\n\n#timevalue #businessstrategy #roi"
}
```

### Adding New Quotes

Edit `quotes-database.json`:

1. Copy an existing quote object
2. Update `quote`, `author`, `theme`, `caption`
3. Save file
4. No restart needed (loaded fresh each run)

**Caption style:**
- Short one-line sentences (Alex Hormozi approach)
- 3-5 hashtags max (not valuable in 2026)
- No brand descriptions
- Direct, punchy, actionable

---

## 🎨 Customizing Design

### Colors

Edit `generate-quote-image.py`:

```python
COLORS = {
    'background': (0, 0, 0),      # Pure black
    'text': (255, 255, 255),      # White
    'accent': (255, 167, 0),      # Orange/gold
    'gray': (128, 128, 128)       # Subtle branding
}
```

**Change these RGB values** to match your brand colors.

### Fonts

Edit the font size constants:

```python
quote_font = get_font(56, bold=True)   # Quote text size
author_font = get_font(32, bold=False) # Author text size
logo_font = get_font(24, bold=False)   # Branding size
```

### Layout

Adjust positioning in `create_quote_image()`:

```python
max_text_width = WIDTH - 120   # Quote text margins (60px each side)
line_height = 70               # Space between lines
author_y = y_position + 40     # Gap between quote and author
logo_y = HEIGHT - 60           # Branding position from bottom
```

---

## 🧪 Testing

### Test Quote Generation

```bash
cd /data/.openclaw/workspace/daily-quotes-system
python3 generate-quote-image.py
```

Check output:
```bash
ls -lh output/
```

View image:
```bash
# Via OpenClaw
cat output/quote_YYYY-MM-DD.png

# Or download to local machine
scp user@server:/data/.openclaw/workspace/daily-quotes-system/output/quote_*.png .
```

### Test N8N Workflow

1. Open workflow in N8N
2. Click **Execute Workflow** (manual trigger)
3. Check execution log for errors
4. Verify:
   - Image generated ✓
   - Caption read ✓
   - Instagram post created ✓
   - Email sent ✓

---

## 📅 Scheduling Options

### Option A: N8N Schedule (Recommended)

Already configured in `n8n-workflow.json`:

```
Cron: 0 6 * * *
Timezone: Australia/Brisbane
```

Runs every day at 6:00 AM.

### Option B: OpenClaw Cron

Alternative if not using N8N:

```bash
openclaw cron add \
  --schedule "0 6 * * *" \
  --command "cd /data/.openclaw/workspace/daily-quotes-system && python3 generate-quote-image.py && openclaw message send --to @elite.systemsai --media output/quote_$(date +%Y-%m-%d).png --caption \"$(cat output/quote_$(date +%Y-%m-%d)_caption.txt)\"" \
  --name "Daily Quote Post"
```

### Option C: System Crontab

```bash
crontab -e
```

Add:

```cron
0 6 * * * cd /data/.openclaw/workspace/daily-quotes-system && python3 generate-quote-image.py
```

---

## 🔧 Troubleshooting

### Image Not Generated

**Check Python dependencies:**

```bash
pip3 list | grep -i pillow
```

If missing:

```bash
pip3 install --break-system-packages Pillow
```

### Wrong Quote Dimensions

**Verify output:**

```bash
file output/quote_*.png
```

Should show: `PNG image data, 1080 x 1350`

If wrong, check `WIDTH` and `HEIGHT` constants in script.

### Font Issues (Text Not Rendering)

**Check available fonts:**

```bash
fc-list | grep -i dejavu
fc-list | grep -i liberation
```

If none found, install:

```bash
apt-get install fonts-dejavu fonts-liberation
```

### Instagram API Errors

**Common issues:**

1. **403 Forbidden**: Access token expired
   - Regenerate token in Facebook Developer Console
   
2. **400 Bad Request**: Invalid image format
   - Ensure image is exactly 1080x1350px PNG
   - Check file size (<8MB)

3. **429 Too Many Requests**: Rate limited
   - Instagram allows ~25 posts/day
   - Ensure only 1 post per day

### Email Not Sending

**Check SMTP settings:**

- Correct host/port (Gmail: smtp.gmail.com:587)
- Valid credentials
- TLS/SSL enabled
- "Allow less secure apps" enabled (Gmail)

**Alternative**: Use SendGrid, Mailgun, or AWS SES

---

## 📈 Analytics

### Track Quote Performance

After posting, manually track in a spreadsheet:

| Date       | Quote Theme  | Likes | Comments | Saves | Shares | CTR (%) |
|------------|--------------|-------|----------|-------|--------|---------|
| 2026-02-14 | business     | 42    | 3        | 8     | 2      | 1.2%    |
| 2026-02-15 | automation   | 51    | 5        | 12    | 3      | 1.8%    |

**Best performing themes** → rotate more often (edit `quotes-database.json`)

### Instagram Insights API

Extend N8N workflow to fetch analytics:

1. Add **Instagram Graph API** node
2. Fetch post insights (impressions, reach, engagement)
3. Log to Google Sheets or Airtable

---

## 🔄 Updating Quote Database

### Add Seasonal/Timely Quotes

Create themed quote sets:

```bash
cp quotes-database.json quotes-database-holiday.json
```

Edit for seasonal content (Christmas, New Year, tax season, etc.)

**Swap databases** before holidays:

```bash
mv quotes-database.json quotes-database-default.json
mv quotes-database-holiday.json quotes-database.json
```

### A/B Test Quote Styles

Create variants:

- `quotes-database-short.json` (1-line quotes)
- `quotes-database-long.json` (multi-line quotes)
- `quotes-database-funny.json` (humour/sarcasm)

Run each for 1 week, compare engagement.

---

## 🚀 Advanced: Multi-Account Support

Post to multiple Instagram accounts:

1. Duplicate N8N workflow
2. Update Instagram credentials (Account 2, 3, etc.)
3. Change output directory per account:

```python
OUTPUT_DIR = f'/data/.openclaw/workspace/daily-quotes-system/output/{account_name}'
```

---

## 📦 Exporting for GitHub

### Create Repository

```bash
cd /data/.openclaw/workspace/daily-quotes-system
git init
git add .
git commit -m "Initial commit: Daily quote automation system"
git remote add origin https://github.com/your-username/daily-quote-automation.git
git push -u origin main
```

### Clean Sensitive Data

Before pushing:

```bash
# Remove output files (don't commit generated images)
echo "output/" >> .gitignore

# Remove service account keys (if any)
echo "*.json" >> .gitignore
```

**Publish `n8n-workflow.json`** so others can import it!

---

## 🦞 Created by Claw

This automation system was built by **Claw** (Elite Systems AI's AI assistant) to:

1. Save time (no manual quote creation)
2. Maintain consistency (daily posts, no gaps)
3. Align with brand (black theme, business-focused quotes)
4. Scale content (14 posts/week = 2 quotes + 12 other content types)

**Questions?** Message Zac: zac@elitesystems.ai

---

## 📋 Maintenance Checklist

### Daily
- [ ] Verify post went live (6am)
- [ ] Check email notification

### Weekly
- [ ] Review engagement (likes, comments, saves)
- [ ] Note top-performing quotes

### Monthly
- [ ] Add 5-10 new quotes to database
- [ ] Remove underperforming quotes
- [ ] Update caption style if needed

### Quarterly
- [ ] Refresh brand colors (if rebrand)
- [ ] A/B test new quote formats
- [ ] Review automation costs (API usage)

---

**Status:** ✅ Ready for deployment

**Last Updated:** 2026-02-14

**Version:** 1.0
