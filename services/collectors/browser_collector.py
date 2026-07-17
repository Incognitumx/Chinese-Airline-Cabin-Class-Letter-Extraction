from playwright.sync_api import sync_playwright


class BrowserCollector:

    def fetch(self, url: str) -> str:

        with sync_playwright() as p:

            browser = p.chromium.launch(headless=True)

            page = browser.new_page()

            page.goto(url, wait_until="domcontentloaded", timeout=60000)

            page.wait_for_timeout(10000)

            target_html = None

            for frame in page.frames:

                try:

                    text = frame.inner_text("body")

                    if "务舱" in text and "经济舱" in text:

                        target_html = frame.content()

                        break

                except Exception:

                    continue

            if target_html is None:

                target_html = page.content()
            """
            with open("browser_debug.html", "w", encoding="utf-8") as f:

                f.write(target_html)
            """
            browser.close()

        return target_html


"""
def _is_cabin_mapping_frame(
    self,
    text: str,
) -> bool:

    keyword_groups = [
        # 舱位代码相关字段
        [
            "订座舱位",
            "舱位代码",
            "舱位序列",
            "舱位",
        ],
        # 积分或累积比例相关字段
        [
            "舱位累积比例",
            "基本累积率",
            "里程累积率",
            "累积比例",
            "累积率",
        ],
        # 至少应出现一种客舱等级
        [
            "头等舱",
            "公务舱",
            "商务舱",
            "经济舱",
            "高级经济舱",
            "超级经济舱",
            "舒适经济舱",
        ],
    ]

    return all(any(keyword in text for keyword in group) for group in keyword_groups)


def _calculate_frame_score(
    self,
    frame,
    text: str,
) -> int:

    keyword_groups = [
        [
            "订座舱位",
            "舱位代码",
            "舱位序列",
            "舱位",
        ],
        [
            "舱位累积比例",
            "基本累积率",
            "里程累积率",
            "累积比例",
            "累积率",
        ],
        [
            "头等舱",
            "公务舱",
            "商务舱",
            "经济舱",
            "高级经济舱",
            "超级经济舱",
            "舒适经济舱",
        ],
    ]

    # 每一组必须至少命中一个
    if not all(any(keyword in text for keyword in group) for group in keyword_groups):
        return -1

    matched_keywords = sum(
        1 for group in keyword_groups for keyword in group if keyword in text
    )

    try:
        table_count = frame.locator("table").count()
    except Exception:
        table_count = 0

    return matched_keywords * 10 + min(table_count, 5)
"""
