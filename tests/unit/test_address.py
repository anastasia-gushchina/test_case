from tests.conftest import client

address_data1 = {
         "formattedAddress": "5 Avenue Anatole France, 75007 Paris, France",
         "postalAddress": {
            "regionCode": "FR",
            "languageCode": "fr",
            "postalCode": "75007",
            "locality": "Paris",
            "addressLines": ["5 Av. Anatole France"]
         },
         "addressComponents": [
            {
               "componentName": {"text": "5", "languageCode": "fr"},
               "componentType": "street_number",
               "confirmationLevel": "CONFIRMED"
            },
            {
               "componentName": {"text": "Paris", "languageCode": "fr"},
               "componentType": "locality",
               "confirmationLevel": "CONFIRMED",
               "inferred": True
            }
         ]
      }

address_data2 = {
        "formatted_address": "1600 Amphitheatre Pkwy, Mountain View, CA 94043, USA",
        "geometry": {
                "location": {
                    "lat": 37.4222804,
                    "lng": -122.0843428
                },
                "location_type": "ROOFTOP",
                "viewport": {
                    "northeast": {
                        "lat": 37.4237349802915,
                        "lng": -122.083183169709
                    },
                    "southwest": {
                        "lat": 37.4210370197085,
                        "lng": -122.085881130292
                    }
                }
            },
        "place_id": "ChIJRxcAvRO7j4AR6hm6tys8yA8",
        "plus_code": {
                "compound_code": "CWC8+W7 Mountain View, CA",
                "global_code": "849VCWC8+W7"
            },
        "types": [
                "street_address"
            ]
        }
address_data3 = {"formatted_address": "new address"}


def test_01_create():

    response = client.post("/address", json={"phone": "+88888", "address": address_data1})
    assert response.status_code == 201
    assert response.json() == address_data1

    response = client.post("/address", json={"phone": "+7(77)7.7", "address": address_data2})
    assert response.status_code == 201
    assert response.json() == address_data2

    response = client.post("/address", json={"phone": "+88888", "address": address_data1})
    assert response.status_code == 409

    response = client.post("/address", json={"phone": "+8(8)-8-88", "address": address_data1})
    assert response.status_code == 409

    response = client.post("/address", json={"phone": "88888", "address": address_data1})
    assert response.status_code == 422


def test_02_update():

    response = client.put("/address", json={"phone": "+88888", "address": address_data2})
    assert response.status_code == 200
    assert response.json() == address_data2

    response = client.put("/address", json={"phone": "+99999", "address": address_data2})
    assert response.status_code == 404

    response = client.put("/address", json={"phone": "+8(8)-8-88", "address": address_data3})
    assert response.status_code == 200
    assert response.json() == address_data3

    response = client.put("/address", json={"phone": "88888", "address": address_data2})
    assert response.status_code == 422


def test_03_get():
    response = client.get("/address/88888")
    assert response.status_code == 200
    assert response.json() == address_data3

    response = client.get("/address/+88888")
    assert response.status_code == 200
    assert response.json() == address_data3

    response = client.get("/address/11188888")
    assert response.status_code == 404


def test_04_delete():
    response = client.delete("/address/88888")
    assert response.status_code == 204

    response = client.delete("/address/+77777")
    assert response.status_code == 204

    response = client.delete("/address/11111")
    assert response.status_code == 404


def test_05_get_list():
    client.post("/address", json={"phone": "+77777", "address": address_data1})
    client.post("/address", json={"phone": "+88888", "address": address_data2})
    client.post("/address", json={"phone": "+99999", "address": address_data3})

    response = client.get("/address/list/10")
    assert response.status_code == 200
    assert len(response.json()) == 3

    response = client.get("/address/list/2")
    assert response.status_code == 200
    assert len(response.json()) == 2

    response = client.get("/address/list/a")
    assert response.status_code == 422
