# Copyright 2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from unittest import TestCase
from unittest.mock import Mock, patch

from hamcrest import assert_that, equal_to

from ..ari_ import ARIClientProxy, _build_ari_http_client


class TestBuildAriHttpClient(TestCase):
    def test_adapter_uses_configured_pool_size(self):
        http_client = _build_ari_http_client(
            'http://localhost:5039', 'xivo', 'secret', pool_size=25
        )

        adapter = http_client.session.get_adapter('http://localhost:5039')
        assert_that(adapter._pool_maxsize, equal_to(25))


class TestARIClientProxyPoolSize(TestCase):
    def test_explicit_pool_size(self):
        proxy = ARIClientProxy('http://localhost:5039', 'xivo', 'secret', pool_size=42)

        assert_that(proxy._pool_size, equal_to(42))


class TestARIClientProxyInitClosesFailedSession(TestCase):
    # HNET-11406: a failed initialisation attempt must not leak its session.
    def test_session_closed_when_client_init_raises(self):
        http_client = Mock()
        proxy = ARIClientProxy('http://localhost:5039', 'xivo', 'secret', pool_size=1)
        with patch(
            'wazo_calld.ari_._build_ari_http_client', return_value=http_client
        ), patch(
            'ari.client.Client.__init__', side_effect=ConnectionError('asterisk down')
        ):
            with self.assertRaises(ConnectionError):
                proxy.init()

        http_client.session.close.assert_called_once_with()
        assert_that(proxy._initialized, equal_to(False))
