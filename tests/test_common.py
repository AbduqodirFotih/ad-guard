import unittest
from unittest.mock import AsyncMock, MagicMock
import common

class GreetingTests(unittest.IsolatedAsyncioTestCase):
    async def test_start_uses_name_and_selected_language(self):
        u=MagicMock(); u.effective_user.first_name='Ali'; u.effective_message.reply_text=AsyncMock()
        c=MagicMock(); c.user_data={'language':'uz'}
        await common.start(u,c)
        self.assertIn('Salom, Ali!',u.effective_message.reply_text.await_args.args[0])
    async def test_language_command_validates_choice(self):
        u=MagicMock(); u.effective_message.reply_text=AsyncMock(); c=MagicMock(); c.user_data={}; c.args=['ru']
        await common.choose_language(u,c); self.assertEqual(c.user_data['language'],'ru')
        c.args=['xx']; await common.choose_language(u,c); self.assertEqual(c.user_data['language'],'ru')
