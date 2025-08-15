# Licensed under the Apache License, Version 2.0 (the "License"); you may
# not use this file except in compliance with the License. You may obtain
# a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
# License for the specific language governing permissions and limitations
# under the License.

from openstack.identity.v3 import endpoint as _endpoint
from openstack.tests.functional import base


class TestEndpoint(base.BaseFunctionalTest):
    def setUp(self):
        super().setUp()

        self.service_name = self.getUniqueString('service')
        self.service_type = self.getUniqueString('type')
        self.service = self.operator_cloud.identity.create_service(
            name=self.service_name,
            type=self.service_type,
        )
        self.addCleanup(
            self.operator_cloud.identity.delete_service, self.service
        )

        self.region_name = self.getUniqueString('region')
        self.region = self.operator_cloud.identity.create_region(
            name=self.region_name
        )
        self.addCleanup(
            self.operator_cloud.identity.delete_region, self.region
        )

        unique_base = self.getUniqueString('endpoint')
        self.test_url = f'https://{unique_base}.example.com/v1'
        self.updated_url = f'https://{unique_base}.example.com/v2'

    def _delete_endpoint(self, endpoint):
        ret = self.operator_cloud.identity.delete_endpoint(endpoint)
        self.assertIsNone(ret)

    def test_endpoint(self):
        # Create endpoint
        endpoint = self.operator_cloud.identity.create_endpoint(
            service_id=self.service.id,
            interface='public',
            url=self.test_url,
            region_id=self.region.id,
            is_enabled=True,
        )
        self.addCleanup(self._delete_endpoint, endpoint)
        self.assertIsInstance(endpoint, _endpoint.Endpoint)
        self.assertIsNotNone(endpoint.id)
        self.assertEqual(self.service.id, endpoint.service_id)
        self.assertEqual('public', endpoint.interface)
        self.assertEqual(self.test_url, endpoint.url)
        self.assertEqual(self.region.id, endpoint.region_id)
        self.assertTrue(endpoint.is_enabled)

        # Update endpoint
        endpoint = self.operator_cloud.identity.update_endpoint(
            endpoint,
            url=self.updated_url,
            is_enabled=False,
        )
        self.assertIsInstance(endpoint, _endpoint.Endpoint)
        self.assertEqual(self.updated_url, endpoint.url)
        self.assertFalse(endpoint.is_enabled)

        # Get endpoint by ID
        endpoint = self.operator_cloud.identity.get_endpoint(endpoint.id)
        self.assertIsInstance(endpoint, _endpoint.Endpoint)
        self.assertEqual(self.updated_url, endpoint.url)
        self.assertFalse(endpoint.is_enabled)

        # Find endpoint
        found_endpoint = self.operator_cloud.identity.find_endpoint(endpoint.id)
        self.assertIsInstance(found_endpoint, _endpoint.Endpoint)
        self.assertEqual(endpoint.id, found_endpoint.id)

        # List endpoints
        endpoints = list(self.operator_cloud.identity.endpoints())
        self.assertIsInstance(endpoints[0], _endpoint.Endpoint)
        endpoint_ids = {ep.id for ep in endpoints}
        self.assertIn(endpoint.id, endpoint_ids)

    def test_endpoint_list_filters(self):
        # Create endpoint for filter testing
        endpoint = self.operator_cloud.identity.create_endpoint(
            service_id=self.service.id,
            interface='internal',
            url=self.test_url,
            region_id=self.region.id,
        )
        self.addCleanup(self._delete_endpoint, endpoint)

        # Test service filter
        service_endpoints = list(
            self.operator_cloud.identity.endpoints(service_id=self.service.id)
        )
        service_endpoint_ids = {ep.id for ep in service_endpoints}
        self.assertIn(endpoint.id, service_endpoint_ids)

        # Test interface filter
        internal_endpoints = list(
            self.operator_cloud.identity.endpoints(interface='internal')
        )
        internal_endpoint_ids = {ep.id for ep in internal_endpoints}
        self.assertIn(endpoint.id, internal_endpoint_ids)

        # Test region filter
        region_endpoints = list(
            self.operator_cloud.identity.endpoints(region_id=self.region.id)
        )
        region_endpoint_ids = {ep.id for ep in region_endpoints}
        self.assertIn(endpoint.id, region_endpoint_ids)
