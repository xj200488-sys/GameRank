# 手动补录历史榜单指南

本指南用于补齐 Apple RSS 不提供的历史日期。只允许人工查看单个日期、单个榜单页面并少量录入，不运行批量抓取脚本。

## 1. 录入位置

编辑 `data/history-us.json`。它是按日期升序排列的快照数组。找到对应日期；若不存在，新增一个快照对象。一个日期的免费榜和付费榜应放在同一个对象中。

## 2. 快照结构

```json
{
  "date": "2026-12-07",
  "updated_at": "2026-12-13T22:00:00+08:00",
  "market": {
    "country": "United States",
    "country_code": "us",
    "storefront": "us",
    "platform": "iOS",
    "device": "iPhone",
    "category": "Games",
    "genre_id": "6014"
  },
  "free": [
    {
      "id": "1234567890",
      "rank": 1,
      "name": "Example Game",
      "artist": "Example Studio",
      "url": "https://apps.apple.com/us/app/id1234567890",
      "artwork": "",
      "category": "Games"
    }
  ],
  "paid": [],
  "provenance": {
    "free": {
      "provider": "Source page name",
      "source_type": "manual_single_page_entry",
      "endpoint": "https://example.com/exact-dated-chart-page",
      "storefront": "us",
      "platform": "iOS",
      "category": "Games",
      "chart": "Top Free",
      "fetched_at": "2026-12-13T22:00:00+08:00",
      "entry_count": 10,
      "source_note": "Manually transcribed from this single dated public chart page."
    },
    "paid": null
  }
}
```

This is a schema example only. Replace every example value with values actually verified from the source. Do not commit placeholder apps or invented source URLs. Calculate and include a SHA-256 over the canonical JSON rows if available; never copy a hash from another chart.

## 3. Manual entry checklist

- Confirm storefront is US, platform is iPhone/iOS, category is Games.
- Confirm the source page date exactly matches the snapshot `date`.
- Copy rank, app name, developer and App Store URL only when visible and verifiable.
- Use the numeric App Store ID from the app URL. If it cannot be verified, do not invent one; find the official App Store listing or leave the row out.
- Enter at least 10 unique apps with unique ranks for each chart being marked complete.
- Keep Top Free and Top Paid provenance separate, even if both came from the same archive site.
- Sort the full history array by date and ensure there is only one object per date.
- Run `python -m unittest discover -s tests -v` before committing.
- Check the website after deployment and confirm the displayed source and date.

A date is complete only when both charts have at least 10 valid rows. A partially entered date must not count as a complete day.
