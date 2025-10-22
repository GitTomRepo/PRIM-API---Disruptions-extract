import json
import pandas as pd
import requests

class IDF_PRIM () :
    def __init__(self, lineCode: str, API_key:str):
        self.lineCode = lineCode
        self.disrupionReport_path = f"./{lineCode}_disruptionReport.csv"
                
        self.fileReport = pd.read_csv(self.disrupionReport_path)
        self.responseAPI = None
        
        self.API_url = "https://prim.iledefrance-mobilites.fr/marketplace/disruptions_bulk/disruptions/v2"
        self.API_KEY = API_key
        
    def LoadResponse_fromFile (self, filePath:str) :
        file = open(filePATH, 'r', encoding='utf-8')
        self.responseAPI = json.load(file)
        file.close()
        
    def LoadResponse_FromAPI (self) :        
        # En-têtes de la requête
        headers = {
            "Accept": 'application/json',
            "apiKey": self.API_KEY
        }

        response = requests.get(self.API_url, headers=headers)

        # Pour afficher la réponse
        print(response.status_code)
        #print(response.json())

        self.responseAPI = response.json()
        
    def GetDisruptionIDs (self, printIDs:bool=False) :
        disruptionIDs = []
        for line in self.responseAPI['lines']:
            if line['id'] == f'line:IDFM:{self.lineCode}' :
                disruptionIDs = line['impactedObjects'][0]['disruptionIds']
                break
            
        if (printIDs) :
            print(disruptionIDs)
            
        # Match the ID of disruption with his content
        for disruption in self.responseAPI['disruptions'] :
            if disruption['id'] in disruptionIDs :
                # Process the disruption
                if (self.processDisruption(disruption)) :
                    print("\t -- NEW ALERT --")
    
    ''' -- Algorithm : Detect new message --
    Is the ID new ?
        -> Yes : Add it to the tab (ALERT)
        -> No : Is the lastUpdate different ?
            -> Yes : Update each column of the selected line (ALERTE)
            -> No : PASS
    '''
    def processDisruption (self, dictDisruption) :
        raiseAlert = False
        
        if dictDisruption['id'] in list(self.fileReport['id']) : # Disruption is not new
            disruptionReport = self.fileReport.loc[self.fileReport['id'] == dictDisruption['id']].iloc[0]
            print(f"{disruptionReport['id']} NOT NEW")
            
            if dictDisruption['lastUpdate'] == disruptionReport['lastUpdate'] : # Disruption not updated
                print(f"\tNot updated")
            else : # Disruption updated
                print(f"\tNew update at {dictDisruption['lastUpdate']}")
                raiseAlert = True
                self.fileReport.loc[self.fileReport['id'] == dictDisruption['id']].iloc[0] = dictDisruption
                
        else : # Disruption is new
            print(f"{dictDisruption['id']} NEW")
            raiseAlert = True
            self.fileReport.loc[len(self.fileReport)] = dictDisruption

        return raiseAlert
    
    def UpdateFileReport (self) :
        self.fileReport.to_csv(self.disrupionReport_path, index=False)

# Get from a json file response
filePATH = './response_1760209872704.json'

# ID of the line to watch on
lineCode = 'C01740'

fileAPI = open('./credential.txt', 'r')
key = fileAPI.readline()

testPRIM = IDF_PRIM(lineCode, key)
testPRIM.LoadResponse_FromAPI()
testPRIM.GetDisruptionIDs()
testPRIM.UpdateFileReport()