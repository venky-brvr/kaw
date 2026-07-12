import unittest

import yaml

from kaw.schema import Route

DATA = """
openapi: 3.1.0
info:
  title: Kingdoms at War API
  version: 1.0.0
servers:
  - url: "https://api.kingdomsatwar.com"
components:
  securitySchemes:
    bearerAuth:
      description: B64 encoded access_token from /login/oauth/.
      type: http
      scheme: bearer
      bearerFormat: access_token
paths:
  /game/poll/notices/:
    post:
      x-alias: poll_notices
      tags:
        - misc
      security:
        - bearerAuth: []
  /game/login/oauth/:
    post:
      x-alias: login
      tags:
        - login
      deprecated: false
      description: Login.
      requestBody:
        content:
          application/x-www-form-urlencoded:
            schema:
              type: object
              required:
                - version
                - client_version
                - channel_id
                - grant_type
                - client_id
                - client_secret
                - scope
                - client_information
              properties:
                refresh_token:
                  type: string
                  description: OAuth refresh token.
                username:
                  type: string
                  description: Email address.
                password:
                  type: string
                  description: Password.
                version:
                  type: integer
                  description: Current KaW version id.
                client_version:
                  type: integer
                  description: Current KaW client version.
                channel_id:
                  type: integer
                  description: 12 for iOS. 16 for Android.
                grant_type:
                  type: string
                  description: password or refresh_token.
                bundle_id:
                  type: string
                  description: ata.squid.kaw for Android. ata.tuna.kaw for iOS. Not required for oauth with refresh token.
                client_id:
                  type: string
                  description: ata.squid.kaw for Android. ata.tuna.kaw for iOS.
                client_secret:
                  type: string
                  description: "n0ts0s3cr3t"
                device_id:
                  type: string
                  description: Unique device ID.
                scope:
                  type: string
                  description: '["all"]'
                client_information:
                  type: object
                  description: Device metadata. Used for linking/identifying devices.
                  properties:
                    af_id: 
                      type: string
                      description: Apps Flyer ID.
                      example: 9714621251145-8496282015300921067
                    android_advertising: 
                      type: string
                      description: Android advertising ID. UUID4.
                      example: d11ba672-ee6a-4768-982b-259177111854
                    app_set_id:
                      type: string
                      description: device id / app set id.
                    android_id: 
                      type: string
                      description: Android ID.
                      example: 4e891804420c5d7a
                    bundle_id: 
                      type: string
                      description: ata.squid.kaw for Android. ata.tuna.kaw for iOS.
                    country: 
                      type: string
                      description: Country code.
                      example: US
                    dpi: 
                      type: string
                      description: Screen DPI.
                      example: xhdpi
                    ether_map: 
                      type: object
                      properties:
                        1: 
                          type: string
                          description: 6 pairs of colon-separated doublets.
                          example: EC:C8:7B:A8:6A:E4
                    hardware_version: 
                      type: string 
                      example: Android|S6506
                    language: 
                      type: string
                      description: Language.
                      example: en
                    limit_ad_tracking: 
                      type: string
                      description: True or False.
                      example: False
                    locale: 
                      type: string
                      example: en_ca
                    os_build: 
                      type: string
                      description: Operating system build string.
                      example: Build/RQ2A.210505.003
                    os_name: 
                      type: string
                      description: Operating system name.
                      example: Android
                    os_version: 
                      type: string
                      description: Operating system version.
                      example: "11"
                    referrer: 
                      type: string
                      example: utm_source=google-play&utm_medium=organic
                    screen_size: 
                      type: string
                      description: Screen size.
                      example: screen_large
                    user_agent: 
                      type: string
                      example: Mozilla\\/5.0 (Linux; Android 11; ALCATEL_ONE_TOUCH_903 Build\\/RQ2A.210505.003; wv) AppleWebKit\\/537.36 (KHTML, like Gecko) Version\\/4.0 Chrome\\/65.0.3325.78 Mobile Safari\\/537.36
                    version_name: 
                      type: integer
                      description: Current KaW version id.
                      example: 186757
"""


class TestRoute(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = yaml.safe_load(DATA)
        cls.oauth_route = Route(
            "/game/login/oauth/",
            "post",
            cls.schema["paths"]["/game/login/oauth/"]["post"],
        )
        cls.poll_notices_route = Route(
            "/game/poll/notices/",
            "post",
            cls.schema["paths"]["/game/poll/notices/"]["post"],
        )

    def oauth_integration(self, route: Route):
        self.assertEqual("/game/login/oauth/", route.get_url())
        self.assertEqual("login", route.get_alias())
        self.assertEqual("Login.", route.get_description())
        self.assertEqual({}, route.get_security())

        def find(name: str):
            return bool([x for x in route.properties.values() if x.name == name])

        self.assertTrue(find("version"))
        self.assertTrue(find("bundle_id"))
        for key in route.properties:
            prop = route.properties[key]
            self.assertEqual(key, prop.name)
            if prop.name == "version":
                self.assertEqual(prop.required, True)
                self.assertEqual(prop.type, "integer")
            if prop.name == "bundle_id":
                self.assertEqual(prop.required, False)
                self.assertEqual(prop.type, "string")

    def test_oauth_route_construction(self):
        self.oauth_integration(self.oauth_route)

    def test_from_schema(self):
        route = Route.from_schema(
            "/game/login/oauth/",
            self.schema["paths"]["/game/login/oauth/"],
        )
        self.oauth_integration(route)

    def test_alias(self):
        pass
