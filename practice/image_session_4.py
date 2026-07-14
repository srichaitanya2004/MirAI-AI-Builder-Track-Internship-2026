import requests
user_prompt="Messi winning the world cup , along with the Argentina football  team"
url=f"https://image.pollinations.ai/prompt/{user_prompt}"
print("Generating for {user_prompt}...")
response=requests.get(url)
print(response)
if response.status_code==200:
    with open("goat.png","wb") as file:
        file.write(response.content)
    print("Success")
else:
    print("Error")