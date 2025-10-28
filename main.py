import copy
import math
import discord
from discord.ext import commands,tasks
from asyncio.tasks import gather
from discord.ext.commands.core import check
import mysql.connector
from datetime import datetime, timedelta
import dict
import aiohttp
import asyncio
  
async def processID(rawID):
  results = rawID['data']['axies']['results']
  ID = [(r['id']) for r in results]
  return ID


async def getBinaryGenes(rawGenes,leng):
  
  binaryList = []
  count = 0
  for a in dict.aList:
    try:
      hexa = rawGenes['data'][a]['genes']
    except:
      print(rawGenes)
    hexa = hexa[2:]
    binary = "{0:08b}".format(int(hexa, 16))
    binaryList.append(binary.zfill(256))
    count+=1
    if(count>=leng):
      return binaryList
  return binaryList

async def getClass(group):
  b = group[0:4]
  if b in dict.classGeneMap:
    return dict.classGeneMap[b]
  else:
    return "Unknown Class"

async def getRegion(group):
  regionBin = group[8:13]
  if regionBin in dict.regionGeneMap:
    return dict.regionGeneMap[regionBin]
  else:
    return "Unknown Region"

async def getPartName(clas, part, region, binary, skinBinary = "00"):
  trait=''
  if binary in dict.binarytraits[clas][part]:
    if (skinBinary == "11"):
      trait = dict.binarytraits[clas][part][binary]["mystic"]
    elif (skinBinary == "10"): 
      trait = dict.binarytraits[clas][part][binary]["xmas"]
    elif (region in dict.binarytraits[clas][part][binary]):
      trait = dict.binarytraits[clas][part][binary][region]
    elif ("global" in dict.binarytraits[clas][part][binary]): 
      trait = dict.binarytraits[clas][part][binary]["global"]
    else:
      trait = "UNKNOWN Regional " + clas + " " + part
  else:
    trait = "UNKNOWN " + clas + " " + part
  return trait

async def getParts(part,group,region):
  skinBinary = group[0:2]
  mystic = skinBinary == "11"
  dClass = dict.classGeneMap[group[2: 6]]
  dBin = group[6:12]
  dName = await getPartName(dClass, part, region, dBin, skinBinary)
  
  r1Class = dict.classGeneMap[group[12:16]]
  r1Bin = group[16:22]
  r1Name = await getPartName(r1Class, part, region, r1Bin)
  
  r2Class = dict.classGeneMap[group[22:26]]
  r2Bin = group[26:32]
  r2Name = await getPartName(r2Class, part, region, r2Bin)
  return {
    "d": {"class": dClass, "gene":dName},
    "r1": {"class": r1Class, "gene":r1Name},
    "r2": {"class": r2Class, "gene":r2Name}
  }
  

async def processBinaryGenes(genes):
  groups = [
    genes[0:32],
    genes[32: 64],
    genes[64:96],
    genes[96:128],
    genes[128:160],
    genes[160:192],
    genes[192:224],
    genes[224:256],
  ]
  clas = await getClass(groups[0])
  region = await getRegion(groups[0])
  eyes = await getParts("eyes",groups[2],region)
  mouth = await getParts("mouth", groups[3], region)
  ears = await getParts("ears", groups[4], region)
  horn = await getParts("horn", groups[5], region)
  back = await getParts("back", groups[6], region)
  tail = await getParts("tail", groups[7], region)
  return {
    "region" : region,
    "class" : clas,
    "eyes": eyes,
    "ears" : ears,
    "mouth" : mouth,
    "horn" : horn,
    "back" : back,
    "tail" :tail
  }

d= 12.5
r1= 3.125
r2= 3.125/3

async def computePurity(genes, requirement):
  #check eyes and ears
  purity=0
  t = "any"
  t2 = "Any"
  if genes["eyes"]["d"]["class"] in requirement["eyes"] or t in requirement["eyes"] or t2 in requirement["eyes"]:
    purity += d
  if genes["eyes"]["r1"]["class"] in requirement["eyes"] or t in requirement["eyes"] or t2 in requirement["eyes"]:
    purity += r1
  if genes["eyes"]["r2"]["class"] in requirement["eyes"] or t in requirement["eyes"] or t2 in requirement["eyes"]:
    purity += r2
  if genes["ears"]["d"]["class"] in requirement["eyes"] or t in requirement["eyes"] or t2 in requirement["eyes"]:
    purity += d
  if genes["ears"]["r1"]["class"] in requirement["eyes"] or t in requirement["eyes"] or t2 in requirement["eyes"]:
    purity += r1
  if genes["ears"]["r2"]["class"] in requirement["eyes"] or t in requirement["eyes"] or t2 in requirement["eyes"]:
    purity += r2

  #check mouth
  if genes["mouth"]["r1"]["gene"] in requirement["mouth"]["r1"]:
    if genes["mouth"]["r2"]["gene"] in requirement["mouth"]["r2"]:
      if genes["mouth"]["d"]["gene"] in requirement["mouth"]["input"]:
        purity += d
      if genes["mouth"]["r1"]["gene"] in requirement["mouth"]["input"]:
        purity += r1
      if genes["mouth"]["r2"]["gene"] in requirement["mouth"]["input"]:
        purity += r2
    else:
      return -1
  else:
    return -1

  #check back
  if genes["back"]["r1"]["gene"] in requirement["back"]["r1"]:
    if genes["back"]["r2"]["gene"] in requirement["back"]["r2"]:
      if genes["back"]["d"]["gene"] in requirement["back"]["input"]:
        purity += d
      if genes["back"]["r1"]["gene"] in requirement["back"]["input"]:
        purity += r1
      if genes["back"]["r2"]["gene"] in requirement["back"]["input"]:
        purity += r2
    else:
      return -1
  else:
    return -1
  
  #check horn 
  if genes["horn"]["r1"]["gene"] in requirement["horn"]["r1"]:
    if genes["horn"]["r2"]["gene"] in requirement["horn"]["r2"]:
      if genes["horn"]["d"]["gene"] in requirement["horn"]["input"]:
        purity += d
      if genes["horn"]["r1"]["gene"] in requirement["horn"]["input"]:
        purity += r1
      if genes["horn"]["r2"]["gene"] in requirement["horn"]["input"]:
        purity += r2
    else:
      return -1
  else:
    return -1

  #check tail
  if genes["tail"]["r1"]["gene"] in requirement["tail"]["r1"]:
    if genes["tail"]["r2"]["gene"] in requirement["tail"]["r2"]:
      if genes["tail"]["d"]["gene"] in requirement["tail"]["input"]:
        purity += d
      if genes["tail"]["r1"]["gene"] in requirement["tail"]["input"]:
        purity += r1
      if genes["tail"]["r2"]["gene"] in requirement["tail"]["input"]:
        purity += r2
    else:
      return -1
  else:
    return -1
  return purity

alertInfo = {}
channelInfo = {}
async def checkAlertGenes(alert,g,auction,breed):
  purity = 0
  if(alert['class']!='Any' and g['class'] not in alert['class'].split(" ")):
    return [False,purity]
  if(breed not in range(alert['breed'],alert['breed2']+1)):
    return [False,purity]
  if(alert['mouth']!='Any' and g['mouth']["d"]["gene"] not in alert['mouth'].split(" ")):
    return [False,purity]
  if(alert['horn']!='Any' and g['horn']["d"]["gene"] not in alert['horn'].split(" ")):
    return [False,purity]
  if(alert['back']!='Any' and g['back']["d"]["gene"] not in alert['back'].split(" ")):
    return [False,purity]
  if(alert['tail']!='Any' and g['tail']["d"]["gene"] not in alert['tail'].split(" ")):
    return [False,purity]

  if(alert['r1mouth']!='Any' and g['mouth']["r1"]["gene"] not in alert['r1mouth'].split(" ")):
    return [False,purity]
  if(alert['r1horn']!='Any' and g['horn']["r1"]["gene"] not in alert['r1horn'].split(" ")):
    return [False,purity]
  if(alert['r1back']!='Any' and g['back']["r1"]["gene"] not in alert['r1back'].split(" ")):
    return [False,purity]
  if(alert['r1tail']!='Any' and g['tail']["r1"]["gene"] not in alert['r1tail'].split(" ")):
    return [False,purity]
  
  if(alert['r2mouth']!='Any' and g['mouth']["r2"]["gene"] not in alert['r2mouth'].split(" ")):
    return [False,purity]
  if(alert['r2horn']!='Any' and g['horn']["r2"]["gene"] not in alert['r2horn'].split(" ")):
    return [False,purity]
  if(alert['r2back']!='Any' and g['back']["r2"]["gene"] not in alert['r2back'].split(" ")):
    return [False,purity]
  if(alert['r2tail']!='Any' and g['tail']["r2"]["gene"] not in alert['r2tail'].split(" ")):
    return [False,purity]
  
  if g["eyes"]["d"]["class"] in alert["eyes"].split(" ") or alert["eyes"]=="Any":
    purity += d
  if g["eyes"]["r1"]["class"] in alert["eyes"].split(" ") or alert["eyes"]=="Any":
    purity += r1
  if g["eyes"]["r2"]["class"] in alert["eyes"].split(" ") or alert["eyes"]=="Any":
    purity += r2
  
  if g["ears"]["d"]["class"] in alert["eyes"].split(" ") or alert["eyes"]=="Any":
    purity += d
  if g["ears"]["r1"]["class"] in alert["eyes"].split(" ") or alert["eyes"]=="Any":
    purity += r1
  if g["ears"]["r2"]["class"] in alert["eyes"].split(" ") or alert["eyes"]=="Any":
    purity += r2
  
  #check mouth
  if g["mouth"]["d"]["gene"] in alert["omouth"].split(" ") or alert["omouth"]=="Any":
      purity += d
  if g["mouth"]["r1"]["gene"] in alert["omouth"].split(" ") or alert["omouth"]=="Any":
    purity += r1
  if g["mouth"]["r2"]["gene"] in alert["omouth"].split(" ") or alert["omouth"]=="Any":
    purity += r2

  #check back
  if g["horn"]["d"]["gene"] in alert["ohorn"].split(" ") or alert["ohorn"]=="Any":
      purity += d
  if g["horn"]["r1"]["gene"] in alert["ohorn"].split(" ") or alert["ohorn"]=="Any":
    purity += r1
  if g["horn"]["r2"]["gene"] in alert["ohorn"].split(" ") or alert["ohorn"]=="Any":
    purity += r2

  #check horn 
  if g["back"]["d"]["gene"] in alert["oback"].split(" ") or alert["oback"]=="Any":
      purity += d
  if g["back"]["r1"]["gene"] in alert["oback"].split(" ") or alert["oback"]=="Any":
    purity += r1
  if g["back"]["r2"]["gene"] in alert["oback"].split(" ") or alert["oback"]=="Any":
    purity += r2

  #check tail
  if g["tail"]["d"]["gene"] in alert["otail"].split(" ") or alert["otail"]=="Any":
      purity += d
  if g["tail"]["r1"]["gene"] in alert["otail"].split(" ") or alert["otail"]=="Any":
    purity += r1
  if g["tail"]["r2"]["gene"] in alert["otail"].split(" ") or alert["otail"]=="Any":
    purity += r2
  
  if(purity<alert['purity']):
    return [False,purity]

  if(auction>alert['price']):
    return [False,purity]

  return [True,purity]


async def getPrice(raw,leng):
  priceList = []
  count=0
  for a in dict.aList:
    try:
      price = raw['data'][a]['auction']['currentPrice']
    except:
      count += 1
      priceList.append(999)
      if(count<leng):
        continue
      else:
        break
    price = float(price)* 10 ** -18
    priceList.append(round(price,4))
    count += 1
    if(count>=leng):
      return priceList
  return priceList

async def getID(raw,leng):
  IDList = []
  count=0
  for a in dict.aList:
    ID = raw['data'][a]['id']
    IDList.append(ID)
    count += 1
    if(count>=leng):
      return IDList
  return IDList

async def getReqClass(st):
  classList = st.split(" ")
  s=[]
  if "Any" in classList:
    for word in dict.classList:
      s.append(word[0].upper() + word[1:].lower())
  else:
    for word in classList:
      s.append(word[0].upper() + word[1:].lower())
  return s

async def mapID(ID):
  m = {}
  num=0
  for i in ID:
    m["axieId"+str(num)] = i
    num+=1
  return m

async def getReqParts(req):
  parts = []
  for part in req["mouth"]["req"]:
    name = dict.nameIDMap[part]
    parts.append(name)
  for part in req["horn"]["req"]:
    name = dict.nameIDMap[part]
    parts.append(name)
  for part in req["back"]["req"]:
    name = dict.nameIDMap[part]
    parts.append(name)
  for part in req["tail"]["req"]:
    name = dict.nameIDMap[part]
    parts.append(name)
  return await parts


#client = discord.Client()

mydb = mysql.connector.connect(
  host="eu02-sql.pebblehost.com",
  user="customer_225403_mydatabase",
  password="Ihatezote@123",
  database="customer_225403_mydatabase"
)

mycursor = mydb.cursor(buffered = True)

#sql = "INSERT INTO users (id,name,status) VALUES (%s,%s,%s)"
#val = ("454035799764369418", "munadaneguy","admin")
#mycursor.execute(sql, val)
#mydb.commit()

async def get_axie_id(session,j,i):
    url = dict.url
    try:
      async with session.post(url, json=j) as resp:
        res = await resp.json()
        keys = res.keys()
        results = res['data']['axies']['results']
        if('errors' in keys):
            return ["error",i]
        return results
    except:
        return ["error",i]


async def findAllAxies(criteria):
  async with aiohttp.ClientSession() as session:
    query=dict.getAxieTotal
    total = 0
    while(1):
      v = {'criteria' : criteria}
      j = {'query': query,'variables':v}
      try:
          async with session.post(dict.url, json=j) as resp:
            res = await resp.json()
            keys = res.keys()
            total = int(res['data']['axies']['total'])
            if('errors' in keys):
              continue
            break
      except:
          continue
    total = math.ceil(total/100)
    if(total<=100):
      index = range(total)
    else:
      index = range(100)
    query=dict.getAxieList
    data = {}
    count = 0
    while(1):
      tasks =[]
      error = []
      for i in index:
          v = {'criteria' : criteria, 'from' : i*100}
          j = {'query': query,'variables':v}
          task = asyncio.ensure_future(get_axie_id(session,j,i))
          tasks.append(task)
      DataList = await gather(*tasks)
      for d in DataList:
        if(d[0]=="error"):
          error.append(d[1])
        else:
          for d2 in d:
            data[d2['id']] = d2
            count+=1 
      if(len(error)==0):
        break
      else:
        index = error[:]
  return data



async def findName(str):
  if(str==None):
    return "None"
  if(str=='none'):
    return "None"
  if(str=="Any"):
    return "Any"
  lst = str.split(" ")
  res = ""
  for ele in lst:
    if(ele in dict.displayIDMap):
      res += dict.displayIDMap[ele]+", "
    else:
      res += ele+", "

  res = res[:-2]
  return res

async def formatGenes(alert,g):
  deyes = g["eyes"]["d"]["class"][:1].upper()+g["eyes"]["d"]["class"][1:]
  r1eyes = g["eyes"]["r1"]["class"][:1].upper()+g["eyes"]["r1"]["class"][1:]
  r2eyes = g["eyes"]["r2"]["class"][:1].upper()+g["eyes"]["r2"]["class"][1:]
  dears = g["ears"]["d"]["class"][:1].upper()+g["ears"]["d"]["class"][1:]
  r1ears = g["ears"]["r1"]["class"][:1].upper()+g["ears"]["r1"]["class"][1:]
  r2ears = g["ears"]["r2"]["class"][:1].upper()+g["ears"]["r2"]["class"][1:]
  mouth = await findName(g["mouth"]["d"]["gene"])
  horn = await findName(g["horn"]["d"]["gene"])
  back = await findName(g["back"]["d"]["gene"])
  tail = await findName(g["tail"]["d"]["gene"])
  r1mouth = await findName(g["mouth"]["r1"]["gene"])
  r1horn = await findName(g["horn"]["r1"]["gene"])
  r1back = await findName(g["back"]["r1"]["gene"])
  r1tail = await findName(g["tail"]["r1"]["gene"])
  r2mouth = await findName(g["mouth"]["r2"]["gene"])
  r2horn = await findName(g["horn"]["r2"]["gene"])
  r2back = await findName(g["back"]["r2"]["gene"])
  r2tail = await findName(g["tail"]["r2"]["gene"])
  return {
    'deyes' : "__"+deyes+"__" if alert['eyes']!='Any' and g["eyes"]["d"]["class"] not in alert['eyes'].split(" ") else deyes,
    'dears' : "__"+dears+"__" if alert['eyes']!='Any' and g["ears"]["d"]["class"] not in alert['eyes'].split(" ") else dears,
    'mouth' : "__"+mouth+"__" if alert['omouth']!='Any' and g["mouth"]["d"]["gene"] not in alert['omouth'].split(" ") else mouth,
    'horn' : "__"+horn+"__" if alert['ohorn']!='Any' and g["horn"]["d"]["gene"] not in alert['ohorn'].split(" ") else horn,
    'back' : "__"+back+"__" if alert['oback']!='Any' and g["back"]["d"]["gene"] not in alert['oback'].split(" ") else back,
    'tail' : "__"+tail+"__" if alert['otail']!='Any' and g["tail"]["d"]["gene"] not in alert['otail'].split(" ") else tail,
    'r1eyes' : "__"+r1eyes+"__" if alert['eyes']!='Any' and g["eyes"]["r1"]["class"] not in alert['eyes'].split(" ") else r1eyes,
    'r1ears' : "__"+r1ears+"__" if alert['eyes']!='Any' and g["ears"]["r1"]["class"] not in alert['eyes'].split(" ") else r1ears,
    'r1mouth' : "__"+r1mouth+"__" if alert['omouth']!='Any' and g["mouth"]["r1"]["gene"] not in alert['omouth'].split(" ") else r1mouth,
    'r1horn' : "__"+r1horn+"__" if alert['ohorn']!='Any' and g["horn"]["r1"]["gene"] not in alert['ohorn'].split(" ") else r1horn,
    'r1back' : "__"+r1back+"__" if alert['oback']!='Any' and g["back"]["r1"]["gene"] not in alert['oback'].split(" ") else r1back,
    'r1tail' : "__"+r1tail+"__" if alert['otail']!='Any' and g["tail"]["r1"]["gene"] not in alert['otail'].split(" ") else r1tail,
    'r2eyes' : "__"+r2eyes+"__" if alert['eyes']!='Any' and g["eyes"]["r2"]["class"] not in alert['eyes'].split(" ") else r2eyes,
    'r2ears' : "__"+r2ears+"__" if alert['eyes']!='Any' and g["ears"]["r2"]["class"] not in alert['eyes'].split(" ") else r2ears,
    'r2mouth' : "__"+r2mouth+"__" if alert['omouth']!='Any' and g["mouth"]["r2"]["gene"] not in alert['omouth'].split(" ") else r2mouth,
    'r2horn' : "__"+r2horn+"__" if alert['ohorn']!='Any' and g["horn"]["r2"]["gene"] not in alert['ohorn'].split(" ") else r2horn,
    'r2back' : "__"+r2back+"__" if alert['oback']!='Any' and g["back"]["r2"]["gene"] not in alert['oback'].split(" ") else r2back,
    'r2tail' : "__"+r2tail+"__" if alert['otail']!='Any' and g["tail"]["r2"]["gene"] not in alert['otail'].split(" ") else r2tail,
  }

async def getList(str,part):
  if(part=="mouth"):
    if(str == "Any"):
      return dict.codeListMouth
    else:
      return str.split(" ")
  if(part=="horn"):
    if(str == "Any"):
      return dict.codeListHorn
    else:
      return str.split(" ")
  if(part=="back"):
    if(str == "Any"):
      return dict.codeListBack
    else:
      return str.split(" ")
  if(part=="tail"):
    if(str == "Any"):
      return dict.codeListTail
    else:
      return str.split(" ")


async def axieStream():
  async with aiohttp.ClientSession() as session:
    query=dict.getAxieLatest
    lastID = []
    clearCount =0 
    new = False
    past = datetime.now()
    while(1):
      if(datetime.now()>past+timedelta(minutes=2)):
        past = datetime.now()
        lastID = lastID[-100:]
        await asyncio.sleep(5)
      i=0
      case = 0
      data = {}
      while(1):
        v= {'from' : i*100}
        j = {'query': query,'variables':v}
        try:
          async with session.post(dict.url, json=j) as resp:
            res = await resp.json()
            keys = res.keys()
            results = res['data']['axies']['results']
            if('errors' in keys):
              continue
            rawID = [(r['id']) for r in results]
            if(len(lastID)!=0):
              for id in lastID:
                if id in rawID:
                  rawID.remove(id)
                  case = 1
              for r in results:
                if(r['id'] in rawID):
                  data[r['id']] = r
              if(case == 1):
                for raw in rawID:
                  lastID.append(raw)
                clearCount += 1
                break
              else:
                i += 1
                continue 
            else:
              for r in results:
                data[r['id']] = r
              for raw in rawID:
                  lastID.append(raw)
              clearCount += 1
              break
        except:
          continue
      leng = len(data)
      if(leng == 0):
        continue
      alertUpdate = copy.deepcopy(alertInfo)
      for d in data:
        hexa = data[d]['genes'][2:]
        binary = "{0:08b}".format(int(hexa, 16))
        binary = binary.zfill(256)
        g = await processBinaryGenes(binary)
        startPrice = float(data[d]['auction']['startingPrice'])* 10 ** -18
        startPrice = round(startPrice,4)
        endPrice = float(data[d]['auction']['endingPrice'])* 10 ** -18
        endPrice = round(endPrice,4)
        deltaPrice = abs(startPrice - endPrice)
        duration = float(data[d]['auction']['duration'])
        if(deltaPrice!=0):
          unitTime = (duration/deltaPrice)
        if(startPrice<endPrice):
          if((60/unitTime)>0.001):
            continue
          print(startPrice,endPrice,duration/3600,60/unitTime)
        startTime = datetime.fromtimestamp(float(data[d]['auction']['startingTimestamp']))
        for alert in alertUpdate:
          aprice =float(alertUpdate[alert]['price'])
          channelID = alertUpdate[alert]['channel']
          if(channelID == "none"):
            channelID = channelInfo[alertUpdate[alert]['id']]
          if(channelID == 'none'):
            continue
          a = await checkAlertGenes(alertUpdate[alert],g,startPrice,data[d]['breedCount'])
          if(a[0]):
            if(startPrice>aprice and endPrice<=aprice):
              extraTime = unitTime*(startPrice-aprice)
              final_time = startTime+ timedelta(minutes=extraTime/60)
              mycursor.execute("insert into time (id,name,aid,date) values (%s,%s,%s,%s)",(alertUpdate[alert]['id'],alertUpdate[alert]['name'],d,final_time.strftime('%Y-%m-%d %H:%M:%S')))
              mydb.commit()
            channel = bot.get_channel(int(channelID))
            time = round(int(data[d]['auction']['duration'])/86400)
            link = 'https://marketplace.axieinfinity.com/axie/{}'.format(d)
            prettyRes = await formatGenes(alertUpdate[alert],g)
            embed=discord.Embed(title="{}".format(d), color=discord.Color.dark_purple(),url = link)
            embed.set_author(name= "{}".format(alertUpdate[alert]['name'].upper()))
            embed.add_field(name= "Class", value = "{}".format(g['class'][:1].upper()+g['class'][1:]), inline = True)
            embed.add_field(name="Breed", value = "{}".format(data[d]['breedCount']),inline=True)
            embed.add_field(name="Price", value = "{}  :arrow_right:  {}  :clock11:  {}d".format(startPrice,endPrice,time),inline=False)
            embed.add_field(name="Purity", value = "{}%".format(round(a[1])),inline=False)
            embed.add_field(name= "D", value="{}\n{} \n{}\n{}\n{}\n{}".format(prettyRes['deyes'],prettyRes['dears'],prettyRes['mouth'],prettyRes['horn'],prettyRes['back'],prettyRes['tail']), inline=True)
            embed.add_field(name= "R1", value="{}\n{}\n{}\n{}\n{}\n{}".format(prettyRes['r1eyes'],prettyRes['r1ears'],prettyRes['r1mouth'],prettyRes['r1horn'],prettyRes['r1back'],prettyRes['r1tail']), inline=True)
            embed.add_field(name= "R2", value="{}\n{}\n{}\n{}\n{}\n{}".format(prettyRes['r2eyes'],prettyRes['r2ears'],prettyRes['r2mouth'],prettyRes['r2horn'],prettyRes['r2back'],prettyRes['r2tail']), inline=True)
            embed.set_thumbnail(url=data[d]['image'])
            await channel.send(embed = embed)
      



async def setAlertList():
  mycursor.execute("select class,mouth,horn,back,tail,omouth,ohorn,oback,otail,r1mouth,r1horn,r1back,r1tail,r2mouth,r2horn,r2back,r2tail,purity,price,eyes,breed,breed2,name,id,channel from builds where alert='true'")
  for x in mycursor:
    info = {}
    id = x[23]
    name = x[22]
    info = {
      'class' : x[0],
      'mouth' : x[1],
      'horn' : x[2],
      'back' : x[3],
      'tail' : x[4],
      'omouth' : x[5],
      'ohorn' : x[6],
      'oback' : x[7],
      'otail' : x[8],
      'r1mouth' : x[9],
      'r1horn' : x[10],
      'r1back' : x[11],
      'r1tail' : x[12],
      'r2mouth' : x[13],
      'r2horn' : x[14],
      'r2back' : x[15],
      'r2tail' : x[16],
      'purity' : x[17],
      'price' : x[18],
      'eyes' : x[19],
      'breed' : x[20],
      'breed2' : x[21],
      'name' : name,
      'id' : id,
      'channel' : x[24]
    }
    alertInfo[id+" "+name] = info

async def setChannelList():
  mycursor.execute("select id,channel from users")
  for x in mycursor:
    channelInfo[x[0]] = x[1]

async def checkAuctionsPrice():
  while(1):
    print("ping")
    asyncio.sleep(10)

async def dateCheck():
  while(True):
    mycursor.execute("select id,name,aid,date from time")
    checkList = []
    for x in mycursor:
      if(datetime.now()>=x[3].strptime('%Y-%m-%d %H:%M:%S')):
        checkList.append({
          'id' : x[0],
          'name' : x[1],
          'aid' : x[2],
          'date' : x[3].strptime('%Y-%m-%d %H:%M:%S')})
    for items in checkList:
      mycursor.execute("delete from time where id=%s,name=%s,aid=%s",(items['id'],items['name'],items['aid']))


    await asyncio.sleep(300)

bot = commands.Bot(command_prefix='!')
@bot.event
async def on_ready():
    print('We have logged in as {0.user}'.format(bot))
    await setAlertList()
    await setChannelList()
    asyncio.ensure_future(axieStream())
    #asyncio.ensure_future(dateCheck())
    


@bot.check
async def is_valid_user(ctx):
  return 1

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        await ctx.send("No such command. Please use !format to find list of all commands")

@bot.command()
async def start(ctx):
  sql = "update users set channel = %s where id = %s"
  val = (ctx.channel.id,ctx.author.id)
  try:
    mycursor.execute(sql,val)
    mydb.commit()
    channelInfo["{}".format(ctx.author.id)] = "{}".format(ctx.channel.id)
  except:
    await ctx.send("Some error occured. Please try again")
    return
  await ctx.send("Alerts will be sent on this channel")

@bot.command()
async def stop(ctx):
  sql = "update users set channel='none' where id = {}".format(ctx.author.id)
  try:
    mycursor.execute(sql)
    mydb.commit()
    channelInfo["{}".format(ctx.author.id)] = 'none'
  except Exception as e:
    await ctx.send("Some error occured: ",e)
    return
  await ctx.send("Alerts has been turned off")

@bot.command()
async def setalert(ctx,build="none",channel="none"):
  if(build =="none"):
    await ctx.send("Wrong Syntax. Please use following syntax:\n\n!setalert yourbuildname") 
    return
  id = ctx.author.id
  switch = "build"
  mycursor.execute("select count(name),alert as numberOfClasses from builds where id=%s AND name=%s",(id,build))
  for x in mycursor:
    if(x[0]==0):
      await ctx.send("Build {} doesn't exist".format(build)) 
      return
    if(x[1] == "true" and channel!="this"):
      await ctx.send("Build {} already has alert turned on".format(build)) 
      return
    if(x[1] == "true" and channel=="this"):
      switch = "channel"
    if(x[1] == "false" and channel=="this"):
      switch = "both"
  try:
    sql = "update builds set alert='true',channel=%s where id=%s and name=%s"
    val = (ctx.channel.id,id,build)
    if(switch=="build"):
      sql = "update builds set alert='true' where id=%s and name=%s"
      val = (id,build)
    if(switch=="channel"):
      sql = "update builds set channel=%s where id=%s and name=%s"
      val = (ctx.channel.id,id,build)
    mycursor.execute(sql,val)
    mydb.commit()
    await setAlertList()
    await ctx.send("Alert set on build {}".format(build)) 
    return 
  except:
    await ctx.send("Error while setting alert") 
    return

@bot.command()
async def stopalert(ctx,build="none"):
  if(build =="none"):
    await ctx.send("Wrong Syntax. Please use following syntax:\n\n!setalert yourbuildname") 
    return
  id = ctx.author.id
  mycursor.execute("select count(name),alert as numberOfClasses from builds where id=%s AND name=%s",(id,build))
  for x in mycursor:
    if(x[0]==0):
      await ctx.send("Build {} doesn't exist".format(build)) 
      return
    if(x[1] == "false"):
      await ctx.send("Build {} already has alert turned off".format(build)) 
      return
    try:
      sql = "update builds set alert='false',channel='none' where id=%s and name=%s"
      val = (id,build)
      mycursor.execute(sql,val)
      mydb.commit()
      alertInfo.pop("{}".format(id)+" "+build)
      await ctx.send("Alert stopped on build {}".format(build)) 
      return          
    except Exception as e:
      await ctx.send("Error while stopping alert: ",e) 
      return

@bot.command()
async def codes(ctx, arg="none"):
  if(arg == 'mouth'):
    await ctx.send(dict.codesmouth)
    return
  elif(arg == 'horn'):
    await ctx.send(dict.codeshorn)
    return
  elif(arg == 'back'):
    await ctx.send(dict.codesback)
    return
  elif(arg == 'tail'):
    await ctx.send(dict.codestail)
    return
  else:
    await ctx.send("Please enter valid body part like mouth, horn, back or tail. Eg: !codes back")
    return

@codes.error
async def codesError(ctx,error):
  if isinstance(error, commands.CheckFailure):
    await ctx.send('Please contact <@454035799764369418> to use me')

@bot.command()
async def createbuild(ctx,build="none",ran=""):
  if(len(ran)>0):
    await ctx.send('Please use "" if your build name contains space') 
    return
  if(build=="none"):
    await ctx.send("Please enter the build name. \nEg:!createbuild newbuild")
    return
  mycursor.execute("select name from builds where id={}".format(ctx.author.id))
  for x in mycursor:
    if(x[0]==build):
      await ctx.send("Build already exists!!!") 
      return
  try:
    sql = "insert into builds (id,name,purity,sort,price,mouth,horn,back,tail,omouth,ohorn,oback,otail,r1mouth,r1horn,r1back,r1tail,r2mouth,r2horn,r2back,r2tail,eyes,class,breed,breed2,alert,channel) values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"
    val = (ctx.author.id,build,85,"purity",0.3,"Any","Any","Any","Any","Any","Any","Any","Any","Any","Any","Any","Any","Any","Any","Any","Any","Any","Any",0,0,"false","none")
    mycursor.execute(sql,val)
    mydb.commit()
    await ctx.send("Build {} created!!".format(build)) 
    return
  except Exception as e:
    await ctx.send(e)

@createbuild.error
async def buildError(ctx,error):
  if isinstance(error, commands.CheckFailure):
    await ctx.send('Please contact <@454035799764369418> to use me')

@bot.command()
async def setclass(ctx,build="none",*clas):
  if(build=="none" or len(clas)==0):
    await ctx.send("Wrong Syntax!!!\n\nCorrect Syntax:\n!setclass buildname classname1 classname2...\nEg: !setclass leafbug plant")
    return
  id = ctx.author.id
  alert = "false"
  mycursor.execute("select count(name),alert as numberOfClasses from builds where id=%s AND name=%s",(id,build))
  for x in mycursor:
    if(x[0]==0):
      await ctx.send("Build {} doesn't exist".format(build)) 
      return
    alert = x[1]
  classText = await dict.checkIfValidClass(clas)
  if(classText == "invalid"):
    await ctx.send("Invalid classes. Please try again") 
    return
  try:
    sql = "update builds set class=%s where id=%s and name=%s"
    val = (classText,id,build)
    mycursor.execute(sql,val)
    mydb.commit()
    await ctx.send("Class set on build {}".format(build)) 
    if(alert == "true"):
      alertInfo["{} {}".format(id,build)]["class"] = classText
      await ctx.send("{} build alert has been reconfigured".format(build)) 
    return          
  except Exception as e:
    await ctx.send(e) 
    return

@setclass.error
async def setclassError(ctx,error):
  if isinstance(error, commands.CheckFailure):
    await ctx.send('Please contact <@454035799764369418> to use me')


@bot.command()
async def seteyes(ctx,build="none",*eyes):
  if(build=="none" or len(eyes)==0):
    await ctx.send("Wrong Syntax!!!\n\nCorrect Syntax:\n!seteyes buildname classname1 classname2...\nEg: !seteyes leafbug plant")
    return
  id = ctx.author.id
  alert = "false"
  mycursor.execute("select count(name),alert as numberOfClasses from builds where id=%s AND name=%s",(id,build))
  for x in mycursor:
    if(x[0]==0):
      await ctx.send("Build {} doesn't exist".format(build)) 
      return
    alert = x[1]
  classText = await dict.checkIfValidEyes(eyes)
  if(classText == "invalid"):
    await ctx.send("Invalid classes. Please try again") 
    return
  try:
    sql = "update builds set eyes=%s where id=%s and name=%s"
    val = (classText,id,build)
    mycursor.execute(sql,val)
    mydb.commit()
    await ctx.send("Class set on build {}".format(build)) 
    if(alert == "true"):
      alertInfo["{} {}".format(id,build)]["eyes"] = classText
      await ctx.send("{} build alert has been reconfigured".format(build))
    return          
  except Exception as e:
    await ctx.send(e) 
    return

@seteyes.error
async def seteyesError(ctx,error):
  if isinstance(error, commands.CheckFailure):
    await ctx.send('Please contact <@454035799764369418> to use me')


@bot.command()
async def setpurity(ctx,build="none",purity= "none"):
  try:
    p= float(purity)
  except:
    await ctx.send("Wrong Syntax. Please use following syntax:\n\n!setpurity yourbuildname purity\nEg: !setpurity leafbug 95") 
    return
  if(build =="none"):
    await ctx.send("Wrong Syntax. Please use following syntax:\n\n!setpurity yourbuildname purity\nEg: !setpurity leafbug 95") 
    return
  id = ctx.author.id
  alert = "false"
  mycursor.execute("select count(name),alert as numberOfClasses from builds where id=%s AND name=%s",(id,build))
  for x in mycursor:
    if(x[0]==0):
      await ctx.send("Build {} doesn't exist".format(build)) 
      return
    alert = x[1]
  if(p>100 or p<0):
    await ctx.send("Purity must be between 0 and 100") 
    return
  try:
    sql = "update builds set purity=%s where id=%s and name=%s"
    val = (p,id,build)
    mycursor.execute(sql,val)
    mydb.commit()
    await ctx.send("Purity set on build {}".format(build)) 
    if(alert == "true"):
      alertInfo["{} {}".format(id,build)]["purity"] = p
      await ctx.send("{} build alert has been reconfigured".format(build))
    return          
  except:
    await ctx.send("Error while setting purity") 
    return

@setpurity.error
async def setpurityError(ctx,error):
  if isinstance(error, commands.CheckFailure):
    await ctx.send('Please contact <@454035799764369418> to use me')


@bot.command()
async def setprice(ctx,build="none",price= "none"):
  try:
    p= float(price)
  except:
    await ctx.send("Wrong Syntax. Please use following syntax:\n\n!setprice yourbuildname price\nEg: !setprice leafbug 0.25") 
    return
  if(build =="none"):
    await ctx.send("Wrong Syntax. Please use following syntax:\n\n!setprice yourbuildname price\nEg: !setprice leafbug 0.25") 
    return
  id = ctx.author.id
  alert = "false"
  mycursor.execute("select count(name),alert as numberOfClasses from builds where id=%s AND name=%s",(id,build))
  for x in mycursor:
    if(x[0]==0):
      await ctx.send("Build {} doesn't exist".format(build)) 
      return
    alert = x[1]
  if(p<0):
    await ctx.send("Price must be greater than 0") 
    return
  try:
    sql = "update builds set price=%s where id=%s and name=%s"
    val = (p,id,build)
    mycursor.execute(sql,val)
    mydb.commit()
    await ctx.send("Price set on build {}".format(build))
    if(alert == "true"):
      alertInfo["{} {}".format(id,build)]["price"] = p
      await ctx.send("{} build alert has been reconfigured".format(build))  
    return          
  except:
    await ctx.send("Error while setting price") 
    return

@setpurity.error
async def setpurityError(ctx,error):
  if isinstance(error, commands.CheckFailure):
    await ctx.send('Please contact <@454035799764369418> to use me')

@bot.command()
async def setbreed(ctx,build="none",breed= -1,breed2=-1):
  b1 = 0
  b2 = 0
  if(build =="none"):
    await ctx.send("Wrong Syntax. Please use following syntax:\n\n!setbreed yourbuildname maximum-breed\nOr\n!setbreed yourbuildname minimum-breed maximum-breed\nEg: !setbreed leafbug 3(Sets it from 0 to 3)\nEg: !setbreed leafbug 1 3(Sets it from 1 to 3)") 
    return
  if(type(breed) == str or type(breed2) == str):
    await ctx.send("Wrong Syntax. Breed count must be a number\n\n!setbreed yourbuildname maximum-breed\nOr\n!setbreed yourbuildname minimum-breed maximum-breed\nEg: !setbreed leafbug 3(Sets it from 0 to 3)\nEg: !setbreed leafbug 1 3(Sets it from 1 to 3)") 
    return
  id = ctx.author.id
  if(breed>7 or breed<0 or breed2>7):
    await ctx.send("Breed count must be between 0 and 7")
    return
  if(breed2>=0):
    b1 = breed
    b2 = breed2
  else:
    b1=0
    b2=breed
  if(b1>b2):
    b1 = breed2
    b2 = breed
  alert = "false"
  mycursor.execute("select count(name),alert as numberOfClasses from builds where id=%s AND name=%s",(id,build))
  for x in mycursor:
    if(x[0]==0):
      await ctx.send("Build {} doesn't exist".format(build)) 
      return
    alert = x[1]
  try:
    sql = "update builds set breed=%s, breed2=%s where id=%s and name=%s"
    val = (b1,b2,id,build)
    mycursor.execute(sql,val)
    mydb.commit()
    await ctx.send("Breed count set on build {}".format(build)) 
    if(alert == "true"):
      alertInfo["{} {}".format(id,build)]["breed"] = b1
      alertInfo["{} {}".format(id,build)]["breed2"] = b2
      await ctx.send("{} build alert has been reconfigured".format(build)) 
    return          
  except:
    await ctx.send("Error while setting breed count") 
    return

@setbreed.error
async def setbreedError(ctx,error):
  if isinstance(error, commands.CheckFailure):
    await ctx.send('Please contact <@454035799764369418> to use me')


@bot.command()
async def setsort(ctx,build="none",sort= "none"):
  if(build =="none" or sort =="none"):
    await ctx.send("Wrong Syntax. Please use following syntax:\n\n!setsort yourbuildname price or !setsort yourbuildname purity") 
    return
  id = ctx.author.id
  mycursor.execute("select count(name) as numberOfClasses from builds where id=%s AND name=%s",(id,build))
  for x in mycursor:
    if(x[0]==0):
      await ctx.send("Build {} doesn't exist".format(build)) 
      return
  if(sort != "price" and sort != "purity"):
    await ctx.send("Please use following syntax:\n\n!setsort yourbuildname price or !setsort yourbuildname purity") 
    return
  try:
    sql = "update builds set sort=%s where id=%s and name=%s"
    val = (sort,id,build)
    mycursor.execute(sql,val)
    mydb.commit()
    await ctx.send("Sort set on build {}".format(build)) 
    return          
  except:
    await ctx.send("Error while setting sort") 
    return

@setsort.error
async def setsortError(ctx,error):
  if isinstance(error, commands.CheckFailure):
    await ctx.send('Please contact <@454035799764369418> to use me')


@bot.command()
async def setmouth(ctx,build="none",*parts):
  if(build=="none" or len(parts)==0):
    await ctx.send("Wrong Syntax!!!\n\nCorrect Syntax:\n!setmouth buildname partname1 partname2 ...!optionalpart1 !optionalpart2 ...r1(partname1,partname2...) ...r2(partname1,partname2...)\nEg: !setmouth mybuild zig serious !goda r1(zig,serious)")
    return
  id = ctx.author.id
  alert = "false"
  mycursor.execute("select count(name),alert as numberOfClasses from builds where id=%s AND name=%s",(id,build))
  for x in mycursor:
    if(x[0]==0):
      await ctx.send("Build {} doesn't exist".format(build)) 
      return
    alert = x[1]
  classText = await dict.checkIfValidPart(parts,"mouth")
  if(classText["input"] == "invalid"):
    await ctx.send("Invalid parts or format. Please use !codes and !format to find correct codes and format respectively") 
    return
  try:
    sql = "update builds set mouth=%s, omouth=%s, r1mouth=%s, r2mouth=%s where id=%s and name=%s"
    val = (classText["req"],classText["input"],classText["r1"],classText["r2"],id,build)
    mycursor.execute(sql,val)
    mydb.commit()
    await ctx.send("Mouth set on build {}".format(build)) 
    if(alert == "true"):
      alertInfo["{} {}".format(id,build)]["mouth"] = classText["req"]
      alertInfo["{} {}".format(id,build)]["omouth"] = classText["input"]
      alertInfo["{} {}".format(id,build)]["r1mouth"] = classText["r1"]
      alertInfo["{} {}".format(id,build)]["r2mouth"] = classText["r2"]
      await ctx.send("{} build alert has been reconfigured".format(build)) 
    return          
  except Exception as e:
    await ctx.send("Error while setting mouth:"+str(e)) 
    return

@setmouth.error
async def setmouthError(ctx,error):
  if isinstance(error, commands.CheckFailure):
    await ctx.send('Please contact <@454035799764369418> to use me')

@bot.command()
async def sethorn(ctx,build="none",*parts):
  if(build=="none" or len(parts)==0):
    await ctx.send("Wrong Syntax!!!\n\nCorrect Syntax:\n!sethorn buildname partname1 partname2 ...!optionalpart1 !optionalpart2 ...r1(partname1,partname2...) ...r2(partname1,partname2...)\nEg: !sethorn mybuild star clam !dual r1(star,clam)")
    return
  id = ctx.author.id
  alert ="false"
  mycursor.execute("select count(name),alert as numberOfClasses from builds where id=%s AND name=%s",(id,build))
  for x in mycursor:
    if(x[0]==0):
      await ctx.send("Build {} doesn't exist".format(build)) 
      return
    alert = x[1]
  classText = await dict.checkIfValidPart(parts,"horn")
  if(classText["input"] == "invalid"):
    await ctx.send("Invalid parts or format. Please use !codes and !format to find correct codes and format respectively") 
    return
  try:
    sql = "update builds set horn=%s, ohorn=%s, r1horn=%s, r2horn=%s where id=%s and name=%s"
    val = (classText["req"],classText["input"],classText["r1"],classText["r2"],id,build)
    mycursor.execute(sql,val)
    mydb.commit()
    await ctx.send("Horn set on build {}".format(build)) 
    if(alert == "true"):
      alertInfo["{} {}".format(id,build)]["horn"] = classText["req"]
      alertInfo["{} {}".format(id,build)]["ohorn"] = classText["input"]
      alertInfo["{} {}".format(id,build)]["r1horn"] = classText["r1"]
      alertInfo["{} {}".format(id,build)]["r2horn"] = classText["r2"]
      await ctx.send("{} build alert has been reconfigured".format(build)) 
    return          
  except Exception as e:
    await ctx.send("Error while setting horn:"+str(e)) 
    return

@sethorn.error
async def sethornError(ctx,error):
  if isinstance(error, commands.CheckFailure):
    await ctx.send('Please contact <@454035799764369418> to use me')


@bot.command()
async def setback(ctx,build="none",*parts):
  if(build=="none" or len(parts)==0):
    await ctx.send("Wrong Syntax!!!\n\nCorrect Syntax:\n!setback buildname partname1 partname2 ...!optionalpart1 !optionalpart2 ...r1(partname1,partname2...) ...r2(partname1,partname2...)\nEg: !setback mybuild bidens r1(bidens) r2(bidens)")
    return
  id = ctx.author.id
  alert = "false"
  mycursor.execute("select count(name),alert as numberOfClasses from builds where id=%s AND name=%s",(id,build))
  for x in mycursor:
    if(x[0]==0):
      await ctx.send("Build {} doesn't exist".format(build)) 
      return
    alert = x[1]
  classText = await dict.checkIfValidPart(parts,"back")
  if(classText["input"] == "invalid"):
    await ctx.send("Invalid parts or format. Please use !codes and !format to find correct codes and format respectively") 
    return
  try:
    sql = "update builds set back=%s, oback=%s, r1back=%s, r2back=%s where id=%s and name=%s"
    val = (classText["req"],classText["input"],classText["r1"],classText["r2"],id,build)
    mycursor.execute(sql,val)
    mydb.commit()
    await ctx.send("Back set on build {}".format(build)) 
    if(alert == "true"):
      alertInfo["{} {}".format(id,build)]["back"] = classText["req"]
      alertInfo["{} {}".format(id,build)]["oback"] = classText["input"]
      alertInfo["{} {}".format(id,build)]["r1back"] = classText["r1"]
      alertInfo["{} {}".format(id,build)]["r2back"] = classText["r2"]
      await ctx.send("{} build alert has been reconfigured".format(build)) 
    return          
  except Exception as e:
    await ctx.send("Error while setting back:"+str(e)) 
    return

@setback.error
async def setbackError(ctx,error):
  if isinstance(error, commands.CheckFailure):
    await ctx.send('Please contact <@454035799764369418> to use me')

@bot.command()
async def settail(ctx,build="none",*parts):
  if(build=="none" or len(parts)==0):
    await ctx.send("Wrong Syntax!!!\n\nCorrect Syntax:\n!settail buildname partname1 partname2 ...!optionalpart1 !optionalpart2 ...r1(partname1,partname2...) ...r2(partname1,partname2...)\nEg: !settail mybuild hare !shiba r1(hare)")
    return
  id = ctx.author.id
  alert = "false"
  mycursor.execute("select count(name),alert as numberOfClasses from builds where id=%s AND name=%s",(id,build))
  for x in mycursor:
    if(x[0]==0):
      await ctx.send("Build {} doesn't exist".format(build)) 
      return
    alert = x[1]
  classText = await dict.checkIfValidPart(parts,"tail")
  if(classText["input"] == "invalid"):
    await ctx.send("Invalid parts or format. Please use !codes and !format to find correct codes and format respectively") 
    return
  try:
    sql = "update builds set tail=%s, otail=%s, r1tail=%s, r2tail=%s where id=%s and name=%s"
    val = (classText["req"],classText["input"],classText["r1"],classText["r2"],id,build)
    mycursor.execute(sql,val)
    mydb.commit()
    await ctx.send("Tail set on build {}".format(build)) 
    if(alert == "true"):
      alertInfo["{} {}".format(id,build)]["tail"] = classText["req"]
      alertInfo["{} {}".format(id,build)]["otail"] = classText["input"]
      alertInfo["{} {}".format(id,build)]["r1tail"] = classText["r1"]
      alertInfo["{} {}".format(id,build)]["r2tail"] = classText["r2"]
      await ctx.send("{} build alert has been reconfigured".format(build)) 
    return          
  except Exception as e:
    await ctx.send("Error while setting tail:"+str(e)) 
    return

@settail.error
async def settailError(ctx,error):
  if isinstance(error, commands.CheckFailure):
    await ctx.send('Please contact <@454035799764369418> to use me')

async def messageCountCheck(ctx):
  return 1

@bot.command()
@commands.check(messageCountCheck)
async def search(ctx,build="none",limit=100):
  if(build == "none"):
    await ctx.send("Syntax:\n!search build-name. Eg: !search koiaquas") 
    return
  id = ctx.author.id
  mycursor.execute("select count(name) as numberOfClasses from builds where id=%s AND name=%s",(id,build))
  for x in mycursor:
    if(x[0]==0):
      await ctx.send("Build {} doesn't exist".format(build)) 
      return
  mycursor.execute("select class,mouth,horn,back,tail,omouth,ohorn,oback,otail,r1mouth,r1horn,r1back,r1tail,r2mouth,r2horn,r2back,r2tail,purity,sort,price,eyes,breed,breed2 as numberOfClasses from builds where id=%s AND name=%s",(id,build))
  reqClass=[]
  parts = []
  b1 = 0
  b2 = 0
  requirement = {}
  for x in mycursor:
    reqClass = await getReqClass(x[0])
    for part in x[1].split(" "):
      if(part!="none" and part!="Any"):
        name = dict.nameIDMap[part]
        parts.append(name)
    for part in x[2].split(" "):
      if(part!="none" and part!="Any"):
        name = dict.nameIDMap[part]
        parts.append(name)
    for part in x[3].split(" "):
      if(part!="none" and part!="Any"):
        name = dict.nameIDMap[part]
        parts.append(name)
    for part in x[4].split(" "):
      if(part!="none" and part!="Any"):
        name = dict.nameIDMap[part]
        parts.append(name)
    eye=[]
    if(x[20]=="Any"):
       eye = ["Any"]
    else:
      eye = x[20].split(" ")
    b1 = x[21]
    b2 = x[22]
    r1mouth = await getList(x[9],"mouth")
    r2mouth = await getList(x[13],"mouth")
    r1horn = await getList(x[10],"horn")
    r2horn = await getList(x[14],"horn")
    r1back = await getList(x[11],"back")
    r2back = await getList(x[15],"back")
    r1tail = await getList(x[12],"tail")
    r2tail = await getList(x[16],"tail")
    inputMouth = await getList(x[5],"mouth")
    inputHorn = await getList(x[6],"horn")
    inputBack = await getList(x[7],"back")
    inputTail = await getList(x[8],"tail")
    reqPrice = x[19]
    sort = x[18]
    reqPurity = x[17]
    requirement = {
            "eyes" : eye,
            "mouth" : {
              "input": inputMouth,
              "r1": r1mouth,
              "r2": r2mouth
            },
            "horn" : {
              "input": inputHorn,
              "r1": r1horn,
              "r2": r2horn
            },
            "back" : {
              "input": inputBack,
              "r1": r1back,
              "r2": r2back
            },
            "tail" : {
              "input": inputTail,
              "r1": r1tail,
              "r2": r2tail
            }
          }
  breed = []
  for i in range(b1,b2+1):
      breed.append(i)
  criteria =  {'classes': reqClass,'breedCount': breed, 'stages': 4, 'parts': parts}
  await ctx.send("Please wait... ")
  DataList = await findAllAxies(criteria)
  output = []
  for data in DataList:
    hexa = DataList[data]['genes'][2:]
    binary = "{0:08b}".format(int(hexa, 16))
    binary = binary.zfill(256)
    price = float(DataList[data]['auction']['currentPrice'])* 10 ** -18
    price = round(price,4)
    g = await processBinaryGenes(binary)
    purity = await computePurity(g,requirement)
    if(purity>reqPurity and price<reqPrice):
      output.append([data,price,purity])
  if(sort == "purity"):
    output = sorted(output, key=lambda x:x[2], reverse=True)
  else:
    output = sorted(output, key=lambda x:x[1])
  count = 0
  res = len(output)
  if(res == 0):
    await ctx.send("No results found")
    return
  '''try:
    sql = "update validity set messages = messages-1 where id={}".format(id)
    mycursor.execute(sql)
    mydb.commit()
  except:
     await ctx.send("Error while deducting messages. Please contact <@454035799764369418>")
     return'''
  tick = 0
  for i in range(res):
    if(tick == count):
      tick += 25
      if(tick>res):
        tick = res
      embed=discord.Embed(title="{} BUILD RESULTS".format(build.upper()), description="Displaying {} to {} out of {} results".format(count+1,tick,res), color=discord.Color.blue())
    count += 1
    link = 'https://marketplace.axieinfinity.com/axie/{}'.format(output[count-1][0])
    price = '{:0.4f}'.format(output[count-1][1])
    purity = str(round(output[count-1][2]))
    name = "*Axie {}*".format(count)
    value = "**ID** = [{}]({})\n**Price** = {} WETH\n**Purity** = {}%".format(output[count-1][0],link,price,purity)
    embed.add_field(name= name, value=value, inline=True)
    if(tick == count):
      await ctx.send(embed=embed)
      if(count==limit):
        return
  return
  #file = discord.File('C:\\Project K\\files\\'+build+'-'+str(id)+'.txt')
  #await ctx.send(file=file, content="Here are your results!")

@search.error
async def searchError(ctx,error):
  if isinstance(error, commands.CheckFailure):
    await ctx.send('Please contact <@454035799764369418> to use me')

@bot.command()
async def showbuild(ctx,build = "none"):
  if(build == "none"):
    await ctx.send("Syntax:\n!showbuild build-name. Eg: !showbuild koiaquas") 
    return
  id = ctx.author.id
  mycursor.execute("select count(name) as numberOfClasses from builds where id=%s AND name=%s",(id,build))
  for x in mycursor:
    if(x[0]==0):
      await ctx.send("Build {} doesn't exist".format(build)) 
      return
  mycursor.execute("select class,mouth,horn,back,tail,omouth,ohorn,oback,otail,r1mouth,r1horn,r1back,r1tail,r2mouth,r2horn,r2back,r2tail,purity,sort,price,eyes,breed,breed2,alert as numberOfClasses from builds where id=%s AND name=%s",(id,build))
  reqClass=[]
  reqEyes = []
  clas = ""
  mouth = ""
  horn = ""
  back = ""
  tail = ""
  option = ""
  r1mouth = ""
  r1horn = ""
  r1back = ""
  r1tail = ""
  r2mouth = ""
  r2horn = ""
  r2back = ""
  r2tail = ""
  eyes = ""
  b = ""
  alert = "false"
  for x in mycursor:
    if(x[0]==None):
      clas ="None"
    else:
      reqClass = await getReqClass(x[0])
      for c in reqClass:
        clas += c+", "
      clas = clas[:-2]
    mouth = await findName(x[1])
    horn = await findName(x[2])
    back = await findName(x[3])
    tail = await findName(x[4])
    omouth = await findName(x[5])
    ohorn = await findName(x[6])
    oback = await findName(x[7])
    otail = await findName(x[8])
    r1mouth = await findName(x[9])
    r1horn = await findName(x[10])
    r1back = await findName(x[11])
    r1tail = await findName(x[12])
    r2mouth = await findName(x[13])
    r2horn = await findName(x[14])
    r2back = await findName(x[15])
    r2tail = await findName(x[16])
    reqEyes = await getReqClass(x[20])
    if "Mech" in reqEyes:
      reqEyes.remove("Mech")
    if "Dusk" in reqEyes:
      reqEyes.remove("Dusk")
    if "Dawn" in reqEyes:
      reqEyes.remove("Dawn")
    for e in reqEyes:
      eyes += e+", "
    eyes = eyes[:-2]
    reqPrice = x[19]
    sort = x[18]
    sort = sort[0].upper()+sort[1:]
    reqPurity = x[17]
    b1 = x[21]
    b2 = x[22]
    alert = x[23]
    if(b1 == 0 and b2 == 0):
      b = str(b1)
    else:
      b = str(b1) + "-" + str(b2)
    if(omouth != "Any"):
      option += omouth+", "
    if(ohorn != "Any"):
      option += ohorn+", "
    if(oback != "Any"):
      option += oback+", "
    if(otail != "Any"):
      option += otail+", "
    if(len(option)==0):
      option = "All Parts"
    else:
      option = option[:-2]
    if(alert == "true"):
      alert = "Alert = On"
    else:
      alert = "Alert = Off"
  embed=discord.Embed(title="{}".format(build.upper()).format(build), color=discord.Color.dark_gold())
  embed.add_field(name= "Max Price", value="{} WETH".format(reqPrice), inline=True)
  embed.add_field(name= "Minimum Purity", value=reqPurity, inline=True)
  embed.add_field(name= "Breed Count", value=b, inline=True)
  embed.add_field(name= "Sort By", value=sort, inline=True)
  embed.add_field(name= "Eyes", value=eyes, inline=True)
  embed.add_field(name= "Class", value=clas, inline=True)
  embed.add_field(name= "Dominant Mouth", value=mouth, inline=True)
  embed.add_field(name= "R1 Mouth", value=r1mouth, inline=True)
  embed.add_field(name= "R2 Mouth", value=r2mouth, inline=True)
  embed.add_field(name= "Dominant Horn", value=horn, inline=True)
  embed.add_field(name= "R1 Horn", value=r1horn, inline=True)
  embed.add_field(name= "R2 Horn", value=r2horn, inline=True)
  embed.add_field(name= "Dominant Back", value=back, inline=True)
  embed.add_field(name= "R1 Back", value=r1back, inline=True)
  embed.add_field(name= "R2 Back", value=r2back, inline=True)
  embed.add_field(name= "Dominant Tail", value=tail, inline=True)
  embed.add_field(name= "R1 Tail", value=r1tail, inline=True)
  embed.add_field(name= "R2 Tail", value=r2tail, inline=True)
  embed.add_field(name= "Purity Parts", value=option, inline=False)
  embed.set_footer(text = alert)
  await ctx.send(embed=embed)

@bot.command()
async def format(ctx):
  await ctx.send("!codes - To find out codes for body parts\nSyntax: !codes part-name\nEg: !codes mouth\nAvailable parts - mouth,horn,back,tail\n\n!createbuild\nSyntax: !createbuild buildname\nEg: !createbuild termis\nNote: You NEED a build if you want to do basically anything.\nWhatever you store inside builds can be acceseed or changed anytime you want\n\n!setclass - To set classes for your build\nSyntax:!setclass buildname class1 class2...\nEg: !setclass termis reptile dusk\nNote: Please seperate your classes using space. Commas aren't accepted\n\n!setpurity\nSyntax: !setpurity buildname purity\nEg: !setpurity termis 95\n\n!setprice\nSyntax: !setprice buildname price\nEg: !setprice termis 0.2\n\n!setsort\nSyntax: !setsort buildname sort\nEg: !setsort termis price\nNote: You canly sort by price or purity\n\n!seteyes\nSyntax: !seteyes buildname class1 class2...\nEg: !seteyes termis bird aqua\nNote: The class eyes that you set will only count as purity. It wont be filtered out.\nNote 2: Setting eyes will automatically apply it to ears as well.\nNote 3: You can also set eyes as any and all classes of eyes will be considered as purity.\n\n!setmouth !sethorn !setback !settail\nSyntax: !setmouth buildname part1 part2... !part3 !part4... r1(part5,part6...) r2(part7,part8...)\nEg: !setback termis snail !croc\nEg 2: !setmouth termis tinyt double r1(tiny,double) r2(tinyt,double)\nNote: Please refer !codes command to find out codes of the parts you want\nNote 2: There must be no space inside r1 or r2 parameters. For example: r1(tinyt, double) won't be accepted.\nNote 3: Use ! symbol before parts if you only want to consider a part as purity but its fine if they don't appear on dominant or recessives.\n\n!showbuild\nSyntax: !showbuild buildname\nEg:!showbuild termis\nNote: This command will let you see the details you saved inside your build.\n\n!search\nSynatx: !search buildname\nEg: !search termis\nNote: This may take a while. Speed depends on how many people using the bot and the axie servers condition")

@bot.command()
async def adduser(ctx,user):
  ...

@bot.command()
async def duplicate(ctx,build = "none",duplicate="none"):
  if(build == "none" or duplicate=="none"):
    await ctx.send("Syntax:\n!duplicate buildname newbuildname. Eg: !duplicate termis newtermis") 
    return
  id = ctx.author.id
  mycursor.execute("select name from builds where id={}".format(ctx.author.id))
  for x in mycursor:
    if(x[0]==duplicate):
      await ctx.send("Build {} already exists!!!".format(duplicate)) 
      return
  mycursor.execute("select count(name) as numberOfclasses,class,mouth,horn,back,tail,omouth,ohorn,oback,otail,r1mouth,r1horn,r1back,r1tail,r2mouth,r2horn,r2back,r2tail,purity,sort,price,eyes,breed,breed2 from builds where id=%s AND name=%s",(id,build))
  clas = ""
  mouth = ""
  horn = ""
  back = ""
  tail = ""
  omouth = ""
  ohorn = ""
  oback = ""
  otail = ""
  r1mouth = ""
  r1horn = ""
  r1back = ""
  r1tail = ""
  r2mouth = ""
  r2horn = ""
  r2back = ""
  r2tail = ""
  eyes = ""
  purity = 85
  sort = "purity"
  price = 0.3
  breed = 0
  breed2 = 0
  for x in mycursor:
    if(x[0]==0):
      await ctx.send("Build {} doesn't exist".format(build)) 
      return
    clas = x[1]
    mouth = x[2]
    horn = x[3]
    back = x[4]
    tail = x[5]
    omouth = x[6]
    ohorn = x[7]
    oback = x[8]
    otail = x[9]
    r1mouth = x[10]
    r1horn = x[11]
    r1back = x[12]
    r1tail = x[13]
    r2mouth = x[14]
    r2horn = x[15]
    r2back = x[16]
    r2tail = x[17]
    purity = x[18]
    sort = x[19]
    price = x[20]   
    eyes = x[21]
    breed = x[22]
    breed2 = x[23]
    try:
      sql = "insert into builds (id,name,purity,sort,price,mouth,horn,back,tail,omouth,ohorn,oback,otail,r1mouth,r1horn,r1back,r1tail,r2mouth,r2horn,r2back,r2tail,eyes,class,breed,breed2,alert,channel) values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"
      val = (ctx.author.id,duplicate,purity,sort,price,mouth,horn,back,tail,omouth,ohorn,oback,otail,r1mouth,r1horn,r1back,r1tail,r2mouth,r2horn,r2back,r2tail,eyes,clas,breed,breed2,"false","none")
      mycursor.execute(sql,val)
      mydb.commit()
      await ctx.send("Build {} created!!".format(duplicate)) 
      return
    except Exception as e:
      await ctx.send(e)

@bot.command()
async def rename(ctx,build = "none",newname="none"):
  if(build == "none" or newname=="none"):
    await ctx.send("Syntax:\n!rename buildname newname. Eg: !rename termis virgin-termis") 
    return
  id = ctx.author.id
  try:
    mycursor.execute("select name from builds where id = %s",[id])
  except Exception as e:
    await ctx.send("Some error occured while connecting to database. Please try again")
    print(e)
    mycursor.reset()
    return
  check = 0
  for x in mycursor:
    if(x[0] == newname):
      await ctx.send("Build {} already exists!!!".format(newname)) 
      return
    if(x[0] == build):
      check = 1
  if(check == 0):
    await ctx.send("Build {} doesn't exist!!!".format(build)) 
    return
  try:
    mycursor.execute("update builds set name=%s where id=%s and name=%s",(newname,id,build))
    mydb.commit()
    await ctx.send("Build {} renamed to {}".format(build,newname))
  except Exception as e:
    await ctx.send("Some error occured while renaming. Please try again later")
    print(e)
    return
  
  
    

bot.run(dict.token)


