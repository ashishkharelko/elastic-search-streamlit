requirements.txt
# streamlit==1.32.0
# elasticsearch==8.11.0
# elasticsearch-dsl==-8.18.0
# pandas==2.1.4
# plotly==5.17.0
# faker==25.0.0  # For generating realistic sample data

## Run Elasticsearch (Local Setup)
download and install Docker Desktop
docker compose up -d
This starts Elasticsearch on http://localhost:9200 (default credentials: elastic/elastic).

docker compose up -d
[+] Running 11/11
 ✔ elasticsearch Pulled                                                                                          216.1s
   ✔ 69a4900fd2ef Pull complete                                                                                    1.7s
   ✔ 93eb87cc64de Pull complete                                                                                    1.5s
   ✔ 9f0b2409f285 Pull complete                                                                                    0.6s
   ✔ 7f8b03cec5ab Pull complete                                                                                  210.5s
   ✔ 84c497127d4d Pull complete                                                                                   17.5s
   ✔ 737c82307a38 Pull complete                                                                                    1.7s
   ✔ 70db4e7a2af7 Pull complete                                                                                   17.2s
   ✔ d1ab6296a7fb Pull complete                                                                                    1.7s
   ✔ 5c20737c5292 Pull complete                                                                                    1.6s
   ✔ 89732bc75041 Pull complete                                                                                    1.5s
[+] Running 3/3
 ✔ Network elastic_default  Created                                                                                0.1s
 ✔ Volume elastic_esdata    Created                                                                                0.0s
 ✔ Container es-demo        Started  



 ## setup fake data
 python setup_data.py
Created index: products_demo
Generated 10000 documents. Starting bulk indexing...
SUCCESS! Indexed 10000 documents.
Total documents in index: 1921

Sample document:
{
  "name": "Stand-alone user-facing hierarchy",
  "description": "Rate soon beat. Develop down half box.",
  "category": "Clothing",
  "price": 360.48,
  "tags": [
    "bestseller"
  ],
  "rating": 1.4,
  "date_added": "2025-03-31"
}


## Now run Streamlit App
(env-elastic) (SYSTEM@ASHISH-LAPTOP-L)>D:\elastic>
28-10-2025-14:49:25.73>streamlit run app.py