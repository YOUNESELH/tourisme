import requests
import os

# Créer le dossier s'il n'existe pas
img_dir = r"config\recomm\static\imgs"
os.makedirs(img_dir, exist_ok=True)

# Télécharger une image magnifique similaire (plage tropicale au coucher de soleil)
url = "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=1400&h=700&fit=crop&auto=format&q=80"

print("📥 Téléchargement de l'image de voyage tripendance...")
response = requests.get(url, timeout=30)

if response.status_code == 200:
    file_path = os.path.join(img_dir, "travel-destination.jpg")
    with open(file_path, 'wb') as f:
        f.write(response.content)
    file_size = os.path.getsize(file_path) / (1024 * 1024)  # Taille en MB
    print(f"✅ Image sauvegardée avec succès!")
    print(f"📍 Chemin: {file_path}")
    print(f"💾 Taille: {file_size:.2f} MB")
else:
    print(f"❌ Erreur téléchargement: {response.status_code}")
