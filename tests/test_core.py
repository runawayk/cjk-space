import unittest

from cjk_space import format_text


class FormatTextTests(unittest.TestCase):
    def test_cjk_and_latin(self):
        self.assertEqual(format_text("使用Python写入"), "使用 Python 写入")

    def test_cjk_and_digits(self):
        self.assertEqual(format_text("第3章"), "第 3 章")

    def test_existing_space_is_kept(self):
        self.assertEqual(format_text("使用 Python 写入"), "使用 Python 写入")

    def test_is_idempotent(self):
        once = format_text("使用Python3写入")
        self.assertEqual(once, "使用 Python3 写入")
        self.assertEqual(format_text(once), once)

    def test_mixed_sentence(self):
        self.assertEqual(
            format_text("我在ChatGPT里问它Python怎么写"),
            "我在 ChatGPT 里问它 Python 怎么写",
        )

    def test_inline_code_is_untouched(self):
        self.assertEqual(
            format_text("使用`git push`上传"), "使用`git push`上传"
        )

    def test_multi_backtick_code_is_untouched(self):
        self.assertEqual(format_text("``中文abc``"), "``中文abc``")

    def test_fenced_code_block_is_untouched(self):
        source = "示例：\n\n```python\nprint('中文abc')\n```\n\n结束abc"
        expected = "示例：\n\n```python\nprint('中文abc')\n```\n\n结束 abc"
        self.assertEqual(format_text(source), expected)

    def test_unclosed_fence_keeps_rest(self):
        source = "正文abc\n```\n中文abc\n"
        self.assertEqual(format_text(source), "正文 abc\n```\n中文abc\n")

    def test_html_tag_attributes_are_untouched(self):
        source = '<span title="中文abc">中文abc</span>'
        expected = '<span title="中文abc">中文 abc</span>'
        self.assertEqual(format_text(source), expected)

    def test_html_comment_is_untouched(self):
        self.assertEqual(
            format_text("<!-- 中文abc -->正文abc"), "<!-- 中文abc -->正文 abc"
        )

    def test_url_is_untouched(self):
        self.assertEqual(
            format_text("地址：https://example.com/中文abc"),
            "地址：https://example.com/中文abc",
        )

    def test_link_text_is_formatted(self):
        self.assertEqual(
            format_text("[中文abc](https://example.com)"),
            "[中文 abc](https://example.com)",
        )

    def test_punctuation_is_not_touched(self):
        self.assertEqual(format_text("中文,English"), "中文,English")

    def test_cjk_only(self):
        self.assertEqual(format_text("中文"), "中文")

    def test_empty(self):
        self.assertEqual(format_text(""), "")

    def test_crlf_line_endings(self):
        self.assertEqual(
            format_text("中文abc\r\n第二行123"), "中文 abc\r\n第二行 123"
        )

    def test_japanese_kana(self):
        self.assertEqual(format_text("テストabcです"), "テスト abc です")


if __name__ == "__main__":
    unittest.main()
