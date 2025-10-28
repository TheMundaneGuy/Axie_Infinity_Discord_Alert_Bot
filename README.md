# 🧬 Axie Infinity Gene Analyzer & Discord Market Alert Bot

### 🎮 What is Axie Infinity?

**Axie Infinity** is a popular blockchain-based game built on the **Ronin Network**, where players collect, breed, and trade digital creatures called **Axies**.  
Each Axie is represented as a unique NFT, and its attributes — like **class**, **body parts**, and **genes** — determine its strength, abilities, and market value.

Behind every Axie lies a **complex genetic code**, stored in hexadecimal format, that encodes its physical and gameplay traits.  
This project leverages the **Axie Infinity GraphQL API** to decode that data, analyze Axie genetics, and track marketplace listings in real time.

---

## 🧩 Project Overview

This project implements a **data-driven Discord bot** that connects directly to the **Axie Infinity GraphQL API** and **MySQL database** to perform:

- **Axie gene analysis** (decoding and mapping genetic data)
- **Market data monitoring** (via API integration)
- **Real-time alerts on Discord** when desired Axies appear for sale

It’s a complete, asynchronous system demonstrating expertise in:
- API integration and GraphQL queries  
- Data parsing and transformation  
- Asynchronous Python programming  
- Database-backed automation and alert systems  

---

## 🚀 Key Features

### 🔗 API Integration
- Connects to the **Axie Infinity GraphQL API** (`https://graphql-gateway.axieinfinity.com/graphql`)
- Fetches real-time auction and genetic data using dynamically built queries.
- Processes API responses asynchronously using `aiohttp` for non-blocking I/O.

### 🧠 Gene Decoding & Trait Mapping
- Decodes Axie gene sequences from hexadecimal → binary → readable traits.
- Extracts Axie class, purity, and body part data using mapping tables from `dict.py`.
- Enables filtering based on dominant, recessive, and regional traits.

### 💬 Discord Bot Automation
- Built using `discord.py` and event-driven architecture.
- Lets users define **Axie builds** (desired gene combinations, purity, and class).
- Sends **instant alerts** to Discord channels when matching Axies are listed.

### 💾 Persistent Data Storage
- Stores build configurations, alert settings, and user preferences using **MySQL**.
- Designed for continuous background polling and scalable multi-user support.

---

## 🧰 Tech Stack

| Layer | Technology |
|--------|-------------|
| **Language** | Python 3.9+ |
| **API Source** | Axie Infinity GraphQL API |
| **Frameworks** | Discord.py, Aiohttp, Asyncio |
| **Database** | MySQL |
| **Version Control** | Git & GitHub |
| **Deployment** | VPS / Cloud compatible |

---

## 📂 Project Structure

```
axie-discord-bot/
│
├── main.py # Discord bot logic, async API handling, and database operations
├── dict.py # GraphQL queries, Axie gene mappings, and validation utilities
├── requirements.txt
└── README.md
```

### 🔍 `dict.py` Highlights
- Contains comprehensive **Axie gene dictionaries** (`binarytraits`, `nametraits`)
- Defines **GraphQL queries** for Axie data (`getAxieList`, `getAxieDetail`, `getAxieTotal`)
- Implements validation and parsing utilities for class and part inputs
- Acts as the **API integration and data mapping layer**

---

## ⚡ Setup Guide

### 1️⃣ Clone Repository

```bash
git clone https://github.com/yourusername/axie-discord-bot.git
cd axie-discord-bot
```
### 2️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```
### 3️⃣ Configure Environment

In `dict.py`:
```bash
token = "YOUR_DISCORD_BOT_TOKEN"
url = 'https://graphql-gateway.axieinfinity.com/graphql'
```
In `main.py`:
```bash
mydb = mysql.connector.connect(
    host="your-database-host",
    user="your-username",
    password="your-password",
    database="your-database"
)
```

## 💬 Discord Commands

| Command  | Description |
| ------------- | ------------- |
| !createbuild <name>	| Create a new Axie build |
| !setclass <build> <classes>	| Set class filters |
| !setmouth / !sethorn / !setback / !settail | Define body part filters |
| !setpurity <build> <value>	| Minimum purity score |
| !setprice <build> <value>	| Max Axie price (WETH) |
| !setalert <build>	| Enable live market alerts |
| !stopalert <build>	| Stop alerts |
| !showbuild <build>	| Display build configuration |
| !search <build>	| Run manual API search |
| !codes <part>	| Show valid Axie part codes |
| !start / !stop	| Enable or disable alert monitoring |

## 🧩 Example Use Case

```bash
!createbuild terminator
!setclass terminator reptile dusk
!setpurity terminator 95
!setprice terminator 0.25
!sethorn terminator unko cerastes
!settail terminator gila
!setalert terminator
```
Now, the bot continuously queries the Axie Infinity GraphQL API, analyzes genetic data, and posts real-time Discord notifications when Axies matching your “terminator” build are listed.

## 🧠 Technical Highlights

✅ API Engineering
- Developed dynamic GraphQL query builders for flexible API calls.
- Managed asynchronous requests with aiohttp to handle large-scale API polling efficiently.
  
✅ Data Engineering & Analysis
- Converted raw API gene data into meaningful, human-readable trait combinations.
- Implemented filtering logic for complex genetic conditions (dominant/recessive traits).
  
✅ Automation & Backend Systems
- Continuous marketplace monitoring using background loops and async tasks.
- Database-backed alert configurations and user state management.
  
✅ Communication System Design
- Implemented an event-driven Discord interface for user interaction.
- Supports multiple concurrent users, each with their own build profiles.

## ✨ Author

Shariq Ali
💼 *Python Developer* | *Data Engineer* | *API Integration Specialist*
