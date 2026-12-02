import requests
import json
import networkx as nx
from itertools import permutations

# dictionary for coin ids and abbreviations to use in the API call.
coin_abv = ["eth", "btc", "ltc", "xrp", "bch", "eos", "ada"]
coin_ids = ["ethereum", "bitcoin", "litecoin", "ripple", "bitcoin-cash", "eos", "cardano"]
coin_dct = {}
#pair the coin ids and abbreviations into a single dictionary for api call.
for i in range(len(coin_abv)): 
    coin_dct[coin_ids[i]] = coin_abv[i]

#split api link into two parts to add in the specific coin ids and abbreviations. 
url1 = "https://api.coingecko.com/api/v3/simple/price?ids="
url2 = "&vs_currencies="

#combine the url parts with the dictionary values for full api call.
url = url1 + ",".join(coin_ids) + url2 + ",".join(coin_abv)
print(url)
request = requests.get(url)
dct = json.loads(request.text)

edges = []

#from the api call, create a list of each edge to and from each coin with their corresponding exchange rate.
for coin_id, rates in dct.items(): 
    from_ticker = coin_dct[coin_id]
    for to_ticker, rate in rates.items(): 
        if from_ticker != to_ticker:
            edges.append((from_ticker, to_ticker, rate))
    
g = nx.DiGraph() # created directed graph
g.add_weighted_edges_from(edges)
# print all nodes
print(g.nodes)

#set path weight and calculate the weight of each path.
def calculate_path_weight(g, path):
    path_weight = 1.0
    for i in range(len(path) - 1):
        path_weight *= g[path[i]][path[i+1]]['weight']
    return path_weight

greatest_factor = float('-inf')
greatest_path = []
greatest_reverse_path = []
smallest_factor = float('inf')
smallest_path = []
smallest_reverse_path = []

#take each node(currency) and find all paths to each other node, then calculate the weight(exchange rate) of each path as well as the reverse path to look for arbitrage oppurtunities. 
for n1, n2 in permutations(g.nodes,2): #permutations returns all pairs
    print("all existing paths from", n1, "to", n2, ":")
    if nx.has_path(g, source=n2, target=n1):
        #Ensures their is a path from the second node to the first node before running. 
        for path in nx.all_simple_paths(g, source=n1, target=n2):
            reverse_path = path[::-1] # reverse of paths from each currency to the other. 
            print(path) # print each path
            path_weight = calculate_path_weight(g, path)  

            #backup check to ensure that if there is no path, the code doesn't fail.
            try:   
                reverse_path_weight = calculate_path_weight(g, reverse_path)
            except KeyError:
                print(f"No path exists from {n2} to {n1}. There is no incoming trades") 
                continue # Skip if reverse path does not exist
            print("path_weight: ", path_weight)
            print("reverse_path: ", reverse_path)
            print("reverse_path_weight: ", reverse_path_weight)
            factor = path_weight * reverse_path_weight
            print("factor: ", factor)

            #keep track of greatest and smallest factors as well as their corresponding paths. 
            if factor > greatest_factor:
                greatest_factor = factor
                greatest_path = path
                greatest_reverse_path = reverse_path
            if factor < smallest_factor:
                smallest_factor = factor
                smallest_path = path
                smallest_reverse_path = reverse_path
    else: 
        print(f"No path exists from {n2} to {n1}. There is no incoming trades") #error handling for cases where a path does not exist (e.g. cardano) where there is no incoming trades. 

#Summary print statements 
print("")
print("Summary of Arbitrage Opportunities:")
print("Smallest Paths weight factor: ", smallest_factor)
print("Paths: ", smallest_path, smallest_reverse_path)
print("Greatest Paths weight factor: ", greatest_factor)
print("Paths: ", greatest_path, greatest_reverse_path)

