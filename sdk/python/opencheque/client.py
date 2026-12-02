"""Generated from api/gateway.openapi.json. Do not edit."""
from opencheque_gateway.models import AnsweredItem, CaseOpened, CaseStatus, Catalogue, ConsentReview, ContactSelection, EmailFallback, OpenCase, ProviderChoice, ProviderChoices, ProviderLink, ProviderOptionsRequest, ProviderSelected, ReceiptEvidence, SelectConsent, Verification, VerifyCase, VerifyCode, VerifyReference
from .transport import SyncTransport, AsyncTransport, encode_id

class GatewayClient(SyncTransport):
    def list_offerings(self) -> Catalogue:
        return self._request('GET', '/v1/catalog/offerings', None, None, Catalogue, 'Catalogue')

    def open_correction_case(self, id: str, body: OpenCase) -> CaseOpened:
        return self._request('POST', f'/v1/disputes/{encode_id(id)}/correction-case', body, 'OpenCase', CaseOpened, 'CaseOpened')

    def get_provider_options(self, id: str, body: ProviderOptionsRequest) -> ProviderChoices:
        return self._request('POST', f'/v1/cases/{encode_id(id)}/provider-options', body, 'ProviderOptionsRequest', ProviderChoices, 'ProviderChoices')

    def select_provider(self, id: str, body: ProviderChoice) -> ProviderSelected:
        return self._request('POST', f'/v1/cases/{encode_id(id)}/provider-choice', body, 'ProviderChoice', ProviderSelected, 'ProviderSelected')

    def get_provider_link(self, id: str) -> ProviderLink:
        return self._request('GET', f'/v1/cases/{encode_id(id)}/provider-link', None, None, ProviderLink, 'ProviderLink')

    def open_case(self, body: OpenCase) -> CaseOpened:
        return self._request('POST', '/v1/cases', body, 'OpenCase', CaseOpened, 'CaseOpened')

    def request_consent(self, id: str, body: SelectConsent) -> CaseStatus:
        return self._request('POST', f'/v1/cases/{encode_id(id)}/consent', body, 'SelectConsent', CaseStatus, 'CaseStatus')

    def get_consent_status(self, id: str) -> CaseStatus:
        return self._request('GET', f'/v1/cases/{encode_id(id)}/consent-status', None, None, CaseStatus, 'CaseStatus')

    def review_consent(self, id: str) -> ConsentReview:
        return self._request('GET', f'/v1/cases/{encode_id(id)}/consent-review', None, None, ConsentReview, 'ConsentReview')

    def select_contact(self, id: str, body: ContactSelection) -> CaseStatus:
        return self._request('POST', f'/v1/cases/{encode_id(id)}/contact', body, 'ContactSelection', CaseStatus, 'CaseStatus')

    def approve_consent(self, id: str, body: VerifyCode) -> CaseStatus:
        return self._request('POST', f'/v1/cases/{encode_id(id)}/consent/verify', body, 'VerifyCode', CaseStatus, 'CaseStatus')

    def email_fallback(self, id: str, body: EmailFallback) -> CaseStatus:
        return self._request('POST', f'/v1/cases/{encode_id(id)}/consent/email-fallback', body, 'EmailFallback', CaseStatus, 'CaseStatus')

    def resend_consent(self, id: str, body: VerifyCase) -> CaseStatus:
        return self._request('POST', f'/v1/cases/{encode_id(id)}/consent/resend', body, 'VerifyCase', CaseStatus, 'CaseStatus')

    def decline_consent(self, id: str) -> CaseStatus:
        return self._request('POST', f'/v1/cases/{encode_id(id)}/decline', None, None, CaseStatus, 'CaseStatus')

    def verify_case(self, id: str, body: VerifyCase) -> Verification:
        return self._request('POST', f'/v1/cases/{encode_id(id)}/verify', body, 'VerifyCase', Verification, 'Verification')

    def verify_program(self, body: VerifyReference) -> Verification:
        return self._request('POST', '/v1/verify/program', body, 'VerifyReference', Verification, 'Verification')

    def verify_single(self, body: VerifyReference) -> Verification:
        return self._request('POST', '/v1/verify', body, 'VerifyReference', Verification, 'Verification')

    def get_receipt_evidence(self, id: str) -> ReceiptEvidence:
        return self._request('GET', f'/v1/receipts/{encode_id(id)}/evidence', None, None, ReceiptEvidence, 'ReceiptEvidence')

    def get_receipt(self, id: str) -> AnsweredItem:
        return self._request('GET', f'/v1/receipts/{encode_id(id)}', None, None, AnsweredItem, 'AnsweredItem')

    def start_consent(self, body: OpenCase) -> CaseStatus:
        return self._request('POST', '/v1/consent/start', body, 'OpenCase', CaseStatus, 'CaseStatus')

    def approve_consent_compat(self, id: str, body: VerifyCode) -> CaseStatus:
        return self._request('POST', f'/v1/consent/{encode_id(id)}/verify', body, 'VerifyCode', CaseStatus, 'CaseStatus')

class AsyncGatewayClient(AsyncTransport):
    async def list_offerings(self) -> Catalogue:
        return await self._request('GET', '/v1/catalog/offerings', None, None, Catalogue, 'Catalogue')

    async def open_correction_case(self, id: str, body: OpenCase) -> CaseOpened:
        return await self._request('POST', f'/v1/disputes/{encode_id(id)}/correction-case', body, 'OpenCase', CaseOpened, 'CaseOpened')

    async def get_provider_options(self, id: str, body: ProviderOptionsRequest) -> ProviderChoices:
        return await self._request('POST', f'/v1/cases/{encode_id(id)}/provider-options', body, 'ProviderOptionsRequest', ProviderChoices, 'ProviderChoices')

    async def select_provider(self, id: str, body: ProviderChoice) -> ProviderSelected:
        return await self._request('POST', f'/v1/cases/{encode_id(id)}/provider-choice', body, 'ProviderChoice', ProviderSelected, 'ProviderSelected')

    async def get_provider_link(self, id: str) -> ProviderLink:
        return await self._request('GET', f'/v1/cases/{encode_id(id)}/provider-link', None, None, ProviderLink, 'ProviderLink')

    async def open_case(self, body: OpenCase) -> CaseOpened:
        return await self._request('POST', '/v1/cases', body, 'OpenCase', CaseOpened, 'CaseOpened')

    async def request_consent(self, id: str, body: SelectConsent) -> CaseStatus:
        return await self._request('POST', f'/v1/cases/{encode_id(id)}/consent', body, 'SelectConsent', CaseStatus, 'CaseStatus')

    async def get_consent_status(self, id: str) -> CaseStatus:
        return await self._request('GET', f'/v1/cases/{encode_id(id)}/consent-status', None, None, CaseStatus, 'CaseStatus')

    async def review_consent(self, id: str) -> ConsentReview:
        return await self._request('GET', f'/v1/cases/{encode_id(id)}/consent-review', None, None, ConsentReview, 'ConsentReview')

    async def select_contact(self, id: str, body: ContactSelection) -> CaseStatus:
        return await self._request('POST', f'/v1/cases/{encode_id(id)}/contact', body, 'ContactSelection', CaseStatus, 'CaseStatus')

    async def approve_consent(self, id: str, body: VerifyCode) -> CaseStatus:
        return await self._request('POST', f'/v1/cases/{encode_id(id)}/consent/verify', body, 'VerifyCode', CaseStatus, 'CaseStatus')

    async def email_fallback(self, id: str, body: EmailFallback) -> CaseStatus:
        return await self._request('POST', f'/v1/cases/{encode_id(id)}/consent/email-fallback', body, 'EmailFallback', CaseStatus, 'CaseStatus')

    async def resend_consent(self, id: str, body: VerifyCase) -> CaseStatus:
        return await self._request('POST', f'/v1/cases/{encode_id(id)}/consent/resend', body, 'VerifyCase', CaseStatus, 'CaseStatus')

    async def decline_consent(self, id: str) -> CaseStatus:
        return await self._request('POST', f'/v1/cases/{encode_id(id)}/decline', None, None, CaseStatus, 'CaseStatus')

    async def verify_case(self, id: str, body: VerifyCase) -> Verification:
        return await self._request('POST', f'/v1/cases/{encode_id(id)}/verify', body, 'VerifyCase', Verification, 'Verification')

    async def verify_program(self, body: VerifyReference) -> Verification:
        return await self._request('POST', '/v1/verify/program', body, 'VerifyReference', Verification, 'Verification')

    async def verify_single(self, body: VerifyReference) -> Verification:
        return await self._request('POST', '/v1/verify', body, 'VerifyReference', Verification, 'Verification')

    async def get_receipt_evidence(self, id: str) -> ReceiptEvidence:
        return await self._request('GET', f'/v1/receipts/{encode_id(id)}/evidence', None, None, ReceiptEvidence, 'ReceiptEvidence')

    async def get_receipt(self, id: str) -> AnsweredItem:
        return await self._request('GET', f'/v1/receipts/{encode_id(id)}', None, None, AnsweredItem, 'AnsweredItem')

    async def start_consent(self, body: OpenCase) -> CaseStatus:
        return await self._request('POST', '/v1/consent/start', body, 'OpenCase', CaseStatus, 'CaseStatus')

    async def approve_consent_compat(self, id: str, body: VerifyCode) -> CaseStatus:
        return await self._request('POST', f'/v1/consent/{encode_id(id)}/verify', body, 'VerifyCode', CaseStatus, 'CaseStatus')
