from app import app
import json

client = app.test_client()

print('GET / ->', client.get('/').status_code)
print(json.dumps(client.get('/').get_json(), indent=2))

resp = client.post('/predict', json={'symptom': 'I think I have dengue'})
print('\nPOST /predict (dengue) ->', resp.status_code)
print(json.dumps(resp.get_json(), indent=2))

resp2 = client.post('/predict', json={'symptom': 'some random symptom'})
print('\nPOST /predict (unknown) ->', resp2.status_code)
print(json.dumps(resp2.get_json(), indent=2))
