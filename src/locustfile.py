import random
import string
import requests
import json
import urllib.parse
from locust import HttpUser, task, between


global_request_counter = 0

def generate_user_id():
    return random.randint(100000000, 999999999)

class UserTest(HttpUser):
    wait_time = between(1, 2)

    @task
    def create_and_login_user(self):
        global global_request_counter

        
        global_request_counter += 1

        
        user_id = generate_user_id()
        user_data = {
            "query_id": "105713",
            "user": {
                "id": user_id,
                "is_bot": False,
                "is_premium": True,
                "first_name": "Test",
                "last_name": "",
                "username": "user_Test",  
                "language_code": "en",
            },
            "auth_date": "1731522274",
            "hash": "testhash"
        }

        
        if global_request_counter % 100 == 0:
            user_data["user"]["username"] = ""  

        node_server_url = "http://localhost:3000"
        response = requests.post(f"{node_server_url}/generateHash", json=user_data)
        if response.status_code == 200:
            try:
                print(f"Ответ от сервера Node.js: {response.text}")
                generated_hash = response.json().get("hash", "")
                if not generated_hash or not isinstance(generated_hash, str):
                    print("Ошибка: Неверный хеш.")
                    return
                user_data["hash"] = generated_hash
            except Exception as e:
                print(f"Ошибка обработки ответа: {e}")
                return
        else:
            print(f"Ошибка при генерации хеша: {response.status_code} - {response.text}")
            return

       
        user_str = json.dumps(user_data['user'], separators=(',', ':'))
        
        query_string = (
            f"query_id={user_data['query_id']}&"
            f"user={urllib.parse.quote(user_str)}&"
            f"auth_date={user_data['auth_date']}&"
            f"hash={user_data['hash']}"
        )

        login_data = {
            "data": query_string,
            "startParam": 0
        }

        print(f"строка запроса для логина: {login_data}")
        
        # 1) Логин невалидным юзером 
        live_server_url = "https://example.com/api/accounts/login"
        headers = {"Content-Type": "application/json"}
        response = self.client.patch(live_server_url, json=login_data, headers=headers)

        print(f"Ответ от сервера логина: {response.status_code} - {response.text}")
        if response.status_code == 404:
            print("Ошибка: Юзер не найден (ожидаемый 404).")
            # 2) Регистрация юзера
            registration_data = {
                "data": query_string,  
                "startParam": "invite_link_test",
                "email": "example@email.com",
                "timezone": "Kyiv/Ukraine",
            }

            print(f"строка запроса для регистрации: {registration_data}")
            registration_url = "https://example.com/api/accounts"
            response = self.client.post(registration_url, json=registration_data, headers=headers)

            print(f"Ответ от сервера регистрации: {response.status_code} - {response.text}")
            if response.status_code == 201:
                print("Юзер зарегистрирован")
                # 3) Логин валидного юзера
                print("Логин валидного юзера")
                response = self.client.patch(live_server_url, json=login_data, headers=headers)

                print(f"Ответ от сервера логина после регистрации: {response.status_code} - {response.text}")
                if response.status_code == 200:
                    print("Успешный логин")
                    # 4) Выполнение таски, айди 2
                    access_token = response.cookies.get("access-token")
                    if access_token:
                        print(f"Access Token получен: {access_token}")
                        task_id = 2
                        complete_task_url = f"https://example.com/api/main-quests/{task_id}/complete"
                        headers["Authorization"] = f"Bearer {access_token}"
                        response = self.client.post(complete_task_url, headers=headers)
                        print(f"Ответ от сервера выполнения задачи: {response.status_code} - {response.text}")
                    else:
                        print("Ошибка: Access Token не получен.")
                else:
                    print(f"Ошибка при логине после регистрации: {response.status_code} - {response.text}")
            else:
                print(f"Ошибка при регистрации: {response.status_code} - {response.text}")
        else:
            print(f"Ошибка при логине: {response.status_code} - {response.text}")
