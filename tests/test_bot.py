import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock
import bot

class GuardTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); bot.DB=str(Path(self.temp.name)/'test.db')
    def tearDown(self): self.temp.cleanup()
    def test_settings_are_per_group_and_persistent(self):
        self.assertFalse(bot.enabled(1)); bot.set_enabled(1,True)
        self.assertTrue(bot.enabled(1)); self.assertFalse(bot.enabled(2))
        bot.set_enabled(1,False); self.assertFalse(bot.enabled(1))
    def test_detects_links_and_entities(self):
        self.assertTrue(bot.contains_link('see https://example.com'))
        self.assertTrue(bot.contains_link('hidden',[MagicMock(type='text_link')]))
        self.assertFalse(bot.contains_link('hello there'))
    async def test_admin_can_enable_moderation(self):
        u=MagicMock(); u.effective_user.id=5; u.effective_chat.id=1; u.effective_chat.type='supergroup'; u.effective_message.reply_text=AsyncMock()
        c=MagicMock(); c.args=['on']; c.bot.get_chat_member=AsyncMock(return_value=MagicMock(status='administrator'))
        await bot.toggle(u,c); self.assertTrue(bot.enabled(1))
    async def test_moderation_skips_admin_and_deletes_member_link(self):
        bot.set_enabled(1,True)
        u=MagicMock(); u.effective_user.id=5; u.effective_chat.id=1; u.effective_message.text='http://example.com'; u.effective_message.caption=None; u.effective_message.entities=[]; u.effective_message.caption_entities=[]; u.effective_message.delete=AsyncMock()
        c=MagicMock(); c.bot.get_chat_member=AsyncMock(return_value=MagicMock(status='administrator'))
        await bot.moderate(u,c); u.effective_message.delete.assert_not_awaited()
        c.bot.get_chat_member.return_value.status='member'; await bot.moderate(u,c); u.effective_message.delete.assert_awaited_once()
    async def test_non_admin_cannot_enable(self):
        u=MagicMock(); u.effective_user.id=5; u.effective_chat.id=1; u.effective_chat.type='group'; u.effective_message.reply_text=AsyncMock()
        c=MagicMock(); c.args=['on']; c.bot.get_chat_member=AsyncMock(return_value=MagicMock(status='member'))
        await bot.toggle(u,c); self.assertFalse(bot.enabled(1))
    async def test_moderation_disabled_by_default(self):
        u=MagicMock(); u.effective_user.id=5; u.effective_chat.id=1; u.effective_message.delete=AsyncMock()
        await bot.moderate(u,MagicMock()); u.effective_message.delete.assert_not_awaited()
