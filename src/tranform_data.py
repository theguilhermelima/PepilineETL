import pandas as pd
import pathlib as Path
import json

import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# '../data/weather_data.json'
path_name = Path(__file__).parent.parent / 'data' / 'weater_data.json'

columns_names_to_drop = ['weather' , 'weather_icon', 'sys.type']

columns_to_normalize_datetime = ['datetime' , 'suprise' , 'sunset']

columns_names_to_rename = {
        "base": "base",
        "visibility": "visibility",
        "dt": "datetime",
        "timezone": "timezone",
        "id": "city_id", 
        "name": "city_name",
        "cod": "code",
        "coord.lon": "longitude",
        "coord.lat": "latitude",
        "main.temp": "temperature",
        "main.feels_like": "feels_like",
        "main.temp_min": "temp_min",
        "main.temp_max": "temp_max",
        "main.pressure": "pressure",
        "main.humidity": "humidity",
        "main.sea_level": "sea_level",
        "main.grnd_level": "grnd_level",
        "wind.speed": "wind_speed",
        "wind.deg": "wind_deg",
        "wind.gust": "wind_gust",
        "clouds.all": "clouds", 
        "sys.type": "sys_type",                 
        "sys.id": "sys_id",                
        "sys.country": "country",                
        "sys.sunrise": "sunrise",                
        "sys.sunset": "sunset",
        # weather_id, weather_main, weather_description 
    }

def create_dataframe(path_name: str) -> pd.DataFrame:

    logging.info("-> Criando DataFrame do arquivo JSON...")
    path = path_name

    if not path.exists():
        # indica erro quando o arquivo nao for encontrado
        raise FileNotFoundError(f"Arquivo nao encontrado: {path}")

        with open(path) as f:
            data = json.load(f)

        
        df = pd.json_normalize(data)
        logging.info(f"\n DataFrame criado com {len(df)} linha(s)")
        return df


def normalize_weather_columns(df: pd.DataFrame) -> pd.DataFrame:
    # passa por cada linha da coluna e pega apens o primeiro item
    df_weather = pd.json_normalize(df['weather'].apply(lambda x: x[0]))

    df_weather = df_weather.rename(columns={
        'id': 'weather_id',
        'main': 'weather_main',
        'description': 'weather_description',
        'icon': 'weather_icon',
    })

    df = pd.concat([df, df_weather], axis=1)
    logging.info(f"\n Coluna 'weather' normalizada - {len(df.columns)} colunas")
    return df

def drop_columns(df: pd.DataFrame, columns_names:list[str]) -> pd.DataFrame:
    logging.info(f"\n Removendo Colunas: {columns_names}")
    df.drop(columns=columns_names)
    logging.info(f"\n Colunas Removidas - {df.columns} colunas restantes")
    return df

def rename_columns(df: pd.DataFrame, columns_names:dict[str, str]) -> pd.DataFrame:
    logging.info(f"\n Renomeando {len(columns_names)} colunas...")
    df = df.remane(columns=columns_names)
    logging.info("\n Colunas renomeadas")
    return df

def normalize_datetime_columns(df: pd.DataFrame, columns_names:list[str]) -> pd.DataFrame:
    logging.info(f"\n Convertendo colunas para datatime {len(columns_names)}")
    for name in columns_names:
        df[name] = pd.to_datetime(df[name], unit='s', utc=True).dt.tz_convert('America/Sao_Paulo')

    logging.info("Colunas convertidas para datetime \n")
    return df

def data_transformation():
    print("\n Iniciando transformacoes")
    df = create_dataframe(path_name)
    df = normalize_weather_columns(df)
    df = drop_columns(df, columns_names_to_drop)
    df = rename_columns(df, columns_names_to_rename)
    df = normalize_datetime_columns(df, columns_to_normalize_datetime)
    logging.info("Transformacoes concluidas \n")
    return df