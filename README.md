# RAG Mini-Project – Local Restaurants & Menus

## 1. Topic

**Chosen Topic:** Local Restaurants & Menus (Leipzig)

This mini-project demonstrates a simple Retrieval-Augmented Generation (RAG) pipeline using Weaviate Cloud as the vector database and a small, custom dataset about local restaurants.

---

## 2. Dataset

The dataset consists of four short Markdown documents stored in the `/data` folder.  
Each file describes one restaurant in Leipzig.

### 2.1. `elster_ufer_cafe.md`

Restaurant: Elster Ufer Café  
Location: Leipzig, by the Weiße Elster river  
Description: Elster Ufer Café is a quiet riverside coffee shop popular with students who come to study in the morning. The menu focuses on light breakfast and brunch: homemade spinach-feta quiche, fresh croissants, yogurt bowls with seasonal fruit, and a daily soup. They offer a student lunch combo with soup and a small salad for 8.50 euros, available on weekdays until 14:00. Drinks include specialty coffee, loose-leaf tea, and homemade lemonade. The atmosphere is calm on weekday mornings, with large tables, power outlets, and reliable Wi-Fi, but it gets busier on sunny weekend afternoons.

### 2.2. `mitte_noodle_bar.md`

Restaurant: Mitte Noodle Bar  
Location: Leipzig city center  
Description: Mitte Noodle Bar is a casual Asian-inspired restaurant that specializes in ramen and stir-fried noodles. Their signature dishes are ramen with slow-cooked pork broth, spicy miso ramen with chili oil, and vegetarian ramen with marinated tofu. Guests can also order wok-fried udon with vegetables or chicken, plus small sides like gyoza and edamame. Prices for main dishes range from 11 to 14 euros, and there is a quick lunch menu for office workers from 12:00 to 14:30. The interior is modern and lively, making it a good option for an informal dinner with friends.

### 2.3. `green_leaf_vegan_diner.md`

Restaurant: Green Leaf Vegan Diner  
Location: Leipzig Südvorstadt  
Description: Green Leaf Vegan Diner is a fully plant-based restaurant focusing on comfort food and colorful bowls. The menu includes a creamy vegan curry with coconut milk and vegetables, baked sweet potato with chickpeas, and several burger options made from lentils or pea-protein patties. They also serve large salad bowls with quinoa, roasted vegetables, and tahini dressing. Most mains cost between 10 and 13 euros, and there is a rotating weekly special under 9.90 euros. The diner has a relaxed, cozy vibe and is popular for casual dinners and weekend meetups among vegan and vegetarian guests.

### 2.4. `steinweg_grillhaus.md`

Restaurant: Steinweg Grillhaus  
Location: Leipzig Gohlis  
Description: Steinweg Grillhaus is a neighborhood grill restaurant known for generous portions and hearty meat dishes. The mixed grill platter with beef, chicken, and sausage is one of the most popular orders and comes with crispy sweet potato fries and a side salad. The menu also features classic schnitzel, grilled vegetables, and a children’s menu. Most main dishes cost between 14 and 18 euros, and there is a family combo for two adults and two children. The atmosphere is casual and lively in the evenings, making it a typical choice for weekend dinners and small celebrations.

---

## 3. Weaviate Setup & Ingestion

### 3.1. Collection

In Weaviate Cloud, I created a collection:

- **Name:** `RestaurantDoc`
- **Properties:**
  - `content` – `text`
  - `source` – `text`
  - `section` – `text`
- **Vectorizer:** `text2vec-weaviate` (default vectorizer in my sandbox cluster)

### 3.2. Ingestion Script

The four Markdown files from `/data` were ingested using the Python Weaviate client (v4):

```python
import os
import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Property, DataType, Configure

WEAVIATE_URL = "https://<your-cluster>.weaviate.cloud"
WEAVIATE_API_KEY = "<your-api-key>"
COLLECTION_NAME = "RestaurantDoc"

client = weaviate.connect_to_weaviate_cloud(
    cluster_url=WEAVIATE_URL,
    auth_credentials=Auth.api_key(WEAVIATE_API_KEY),
)

existing = [c.name for c in client.collections.list_all()]

if COLLECTION_NAME not in existing:
    restaurants = client.collections.create(
        name=COLLECTION_NAME,
        properties=[
            Property(name="content", data_type=DataType.TEXT),
            Property(name="source", data_type=DataType.TEXT),
            Property(name="section", data_type=DataType.TEXT),
        ],
        vector_config=Configure.Vectors.text2vec_weaviate(),
    )
else:
    restaurants = client.collections.get(COLLECTION_NAME)

DATA_DIR = "./data"

for filename in os.listdir(DATA_DIR):
    if not (filename.endswith(".md") or filename.endswith(".txt")):
        continue

    path = os.path.join(DATA_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        content = f.read().strip()

    restaurants.data.insert(
        {
            "content": content,
            "source": filename,
            "section": "menu_and_description",
        }
    )

print("Ingestion done.")
client.close()
```

---

## 4. Questions

I defined five questions about the dataset:

**Lexical (use exact wording from the docs):**

1. **Q1:** Which restaurant offers a student lunch combo with soup and a small salad?
2. **Q2:** Where can I order spicy miso ramen in Leipzig?

**Semantic / paraphrased:**

3. **Q3:** I’m craving a big plate of grilled meat with fries. Which local place would fit that best?
4. **Q4:** Recommend a calm café by the river where I can study in the morning with coffee and Wi-Fi.
5. **Q5:** What is a good option for a fully plant-based dinner with curry or burgers under 15 euros?

---

## 5. Retrieval Queries

### 5.1. Semantic Retrieval (`nearText`)

For each question, I queried the `RestaurantDoc` collection using `nearText`.  
General template:

```graphql
{
  Get {
    RestaurantDoc(nearText: { concepts: ["<query text>"] }, limit: 3) {
      content
      source
      section
      _additional {
        distance
      }
    }
  }
}
```

Concrete examples:

- **Q1 (student lunch combo):**

  ```graphql
  {
    Get {
      RestaurantDoc(
        nearText: {
          concepts: ["student lunch combo with soup and a small salad"]
        }
        limit: 3
      ) {
        content
        source
        section
        _additional {
          distance
        }
      }
    }
  }
  ```

- **Q2 (spicy miso ramen):**

  ```graphql
  {
    Get {
      RestaurantDoc(
        nearText: { concepts: ["spicy miso ramen in Leipzig"] }
        limit: 3
      ) {
        content
        source
        section
        _additional {
          distance
        }
      }
    }
  }
  ```

- **Q3 (grilled meat with fries):**

  ```graphql
  {
    Get {
      RestaurantDoc(
        nearText: { concepts: ["big plate of grilled meat with fries"] }
        limit: 3
      ) {
        content
        source
        section
        _additional {
          distance
        }
      }
    }
  }
  ```

- **Q4 (calm café by the river):**

  ```graphql
  {
    Get {
      RestaurantDoc(
        nearText: {
          concepts: [
            "calm cafe by the river to study in the morning with coffee and Wi-Fi"
          ]
        }
        limit: 3
      ) {
        content
        source
        section
        _additional {
          distance
        }
      }
    }
  }
  ```

- **Q5 (fully plant-based dinner):**

  ```graphql
  {
    Get {
      RestaurantDoc(
        nearText: {
          concepts: [
            "fully plant-based dinner with curry or burgers under 15 euros"
          ]
        }
        limit: 3
      ) {
        content
        source
        section
        _additional {
          distance
        }
      }
    }
  }
  ```

### 5.2. BM25 Retrieval (Bonus)

To compare BM25 with semantic retrieval, I also ran two BM25 queries:

```graphql
{
  Get {
    RestaurantDoc(
      bm25: { query: "student lunch combo soup small salad" }
      limit: 3
    ) {
      content
      source
      section
      _additional {
        score
      }
    }
  }
}
```

```graphql
{
  Get {
    RestaurantDoc(bm25: { query: "spicy miso ramen Leipzig" }, limit: 3) {
      content
      source
      section
      _additional {
        score
      }
    }
  }
}
```

---

## 6. Retrieval Results (Top-k)

Screenshots of the Weaviate Cloud Query Console for all five `nearText` queries and two BM25 queries are stored in the `screens/` folder.

- Semantic (`nearText`) results:

  - `screens/q1-student-lunch.png`
  - `screens/q2-spicy-ramen.png`
  - `screens/q3-grilled-meat.png`
  - `screens/q4-calm-cafe.png`
  - `screens/q5-plant-based.png`

- BM25 results (bonus):
  - `screens/bm25-1.png`
  - `screens/bm25-2.png`

In all cases, the top-1 hit for `nearText` matched the "correct" restaurant:

- Q1 → `elster_ufer_cafe.md`
- Q2 → `mitte_noodle_bar.md`
- Q3 → `steinweg_grillhaus.md`
- Q4 → `elster_ufer_cafe.md`
- Q5 → `green_leaf_vegan_diner.md`

---

## 7. Plain LLM vs RAG Answers

For each question, I compared:

1. A **plain LLM answer** without any retrieval context.
2. A **RAG answer** where the top retrieved document(s) were passed as CONTEXT to the model.

### Prompt template for RAG

```text
You are a helpful assistant answering questions about local restaurants in Leipzig.

Use ONLY the information from the CONTEXT to answer the question.
If the answer is not in the context, say that the context does not contain enough information.

CONTEXT:
<<<
[retrieved content from Weaviate]
>>>

QUESTION:
[question text]
```

### Q1 – Student lunch combo

**Question:**  
Which restaurant offers a student lunch combo with soup and a small salad?

**Plain LLM (no retrieval):**

> Many cafés and bistros in Leipzig offer student lunch deals that include soup and a salad, often around 7–10 euros.  
> Typically these are smaller lunch menus available on weekdays until early afternoon in areas near universities or student housing, but the exact restaurant would depend on where in the city you are.

**RAG (with retrieved context from `elster_ufer_cafe.md`):**

> The student lunch combo with soup and a small salad is offered by **Elster Ufer Café**.  
> It is a quiet riverside coffee shop by the Weiße Elster river, and the combo costs **8.50 euros** and is available on weekdays until **14:00**.

---

### Q2 – Spicy miso ramen

**Question:**  
Where can I order spicy miso ramen in Leipzig?

**Plain LLM:**

> In Leipzig, spicy miso ramen is usually found at ramen or Asian noodle bars in the city center.  
> Many such places offer pork-based broth with chili oil as well as vegetarian options, so checking a noodle bar near the main shopping streets or the inner city is a good starting point.

**RAG (context from `mitte_noodle_bar.md`):**

> You can order spicy miso ramen at **Mitte Noodle Bar** in Leipzig city center.  
> The restaurant specializes in ramen and stir-fried noodles, and one of their signature dishes is **spicy miso ramen with chili oil**.

---

### Q3 – Big plate of grilled meat with fries

**Question:**  
I’m craving a big plate of grilled meat with fries. Which local place would fit that best?

**Plain LLM:**

> A local grill restaurant or steakhouse would be the best choice for that kind of meal.  
> Look for a neighborhood place that serves mixed grill platters with different kinds of meat and sides like fries and salad; these are common in German cities and are often popular for casual dinners.

**RAG (context from `steinweg_grillhaus.md`):**

> The restaurant that best fits this description is **Steinweg Grillhaus** in Leipzig Gohlis.  
> It is known for generous portions and hearty meat dishes, especially a **mixed grill platter with beef, chicken, and sausage** served with **crispy sweet potato fries and a side salad**. The atmosphere is casual and lively in the evenings.

---

### Q4 – Calm café by the river for studying

**Question:**  
Recommend a calm café by the river where I can study in the morning with coffee and Wi-Fi.

**Plain LLM:**

> A good option would be to look for a riverside café that opens early and advertises Wi-Fi and large tables.  
> In many cities, cafés near the river are busy on weekends but quieter on weekday mornings, making them well suited for working with a laptop over coffee.

**RAG (context from `elster_ufer_cafe.md`):**

> **Elster Ufer Café** is a good match.  
> It is a quiet coffee shop located by the **Weiße Elster river** and is popular with students who come to study in the morning. The café offers specialty coffee, reliable **Wi-Fi**, large tables, and power outlets. The atmosphere is calm on weekday mornings and only gets busy on sunny weekend afternoons.

---

### Q5 – Fully plant-based dinner with curry or burgers

**Question:**  
What is a good option for a fully plant-based dinner with curry or burgers under 15 euros?

**Plain LLM:**

> A vegan or vegetarian restaurant that focuses on plant-based comfort food would be ideal.  
> Many such places offer curries based on coconut milk or vegetables and veggie burgers priced below 15 euros, especially in trendy or student districts of the city.

**RAG (context from `green_leaf_vegan_diner.md`):**

> A strong option is **Green Leaf Vegan Diner** in Leipzig Südvorstadt.  
> It is fully plant-based and serves a **creamy vegan curry with coconut milk and vegetables**, baked sweet potato with chickpeas, and several **burger options made from lentils or pea-protein patties**. Most main dishes cost between **10 and 13 euros**, and there is also a weekly special under **9.90 euros**, so it fits well within the 15-euro budget.

---

## 8. Reflection & Evaluation

Semantic retrieval with `nearText` worked very well on this small restaurant dataset.  
For the two lexical questions (Q1 and Q2), the correct document appeared as the top-1 result: Elster Ufer Café for the student lunch combo and Mitte Noodle Bar for spicy miso ramen. More importantly, for the three paraphrased questions (Q3–Q5), semantic retrieval still returned the intended restaurant within the top-3 results. Phrases such as “big plate of grilled meat with fries”, “calm café by the river”, and “fully plant-based dinner with curry or burgers under 15 euros” were successfully mapped to Steinweg Grillhaus, Elster Ufer Café, and Green Leaf Vegan Diner, even though these exact wordings never appeared in the documents.

The comparison between plain LLM answers and RAG answers highlights the value of retrieval.  
Without retrieval, the model produced generic, city-agnostic suggestions (“look for a grill restaurant”, “check cafés near the river”, “find a vegan restaurant with curries and burgers”), which did not reference my specific dataset and could apply to almost any city. With RAG, the answers became grounded and precise: they named concrete restaurants, mentioned signature dishes, price ranges, locations, and even details such as Wi-Fi, power outlets, and opening patterns. The main limitation observed is that with a very small corpus and overlapping concepts (e.g., two restaurants both offering lunch deals), lower-rank results can sometimes look somewhat relevant even when they are not the primary target. In a larger, noisier corpus, it would be important to tune `top-k` and possibly combine BM25 with semantic search (hybrid retrieval) to balance exact term matching with semantic similarity.

### BM25 vs Semantic

BM25 worked extremely well for very lexical queries (Q1 and Q2).  
When the query contained almost exactly the same terms as the document (e.g., “spicy miso ramen Leipzig”), the correct document was ranked first with a high BM25 score. However, BM25 struggled with the more paraphrased, semantic questions, because they did not share many literal tokens with the document texts. In contrast, semantic retrieval handled these paraphrases without difficulty. This suggests that a hybrid approach (combining BM25 with `nearText`) would be ideal in a production system: BM25 can exploit exact matches for precise queries, while semantic vectors provide robustness to rephrasing and more abstract questions.
