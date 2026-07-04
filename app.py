from fastapi import FastAPI
from fastapi.responses import JSONResponse
from schema.user_input import InputData
from schema.prediction_response import PredictionResponse
from Model.predict import predict_output,model,MODEL_VERSION
   
app = FastAPI()

@app.get("/")
def home():
    return {"message": "Insurance Premium Category Predictor API"}

@app.get("/health")
def health_cheak():
    return{
        'status':'ok',
        'version':MODEL_VERSION,
        'model_loaded':model is not None
    }

@app.post("/predict", response_model=PredictionResponse)
def predict(input_data: InputData):

    user_input = {
        "bmi": input_data.bmi,
        "age_group": input_data.age_group,
        "lifestyle_risk": input_data.lifestyle_risk,
        "city_tier": input_data.city_tier,
        "income_lpa": input_data.income_lpa,
        "occupation": input_data.occupation
    }

    import pandas as pd

    try:
        prediction = predict_output(user_input)
        probabilities = model.predict_proba(pd.DataFrame([user_input]))[0].tolist()
        classes = model.classes_.tolist()
        proba_dict = {cls: round(prob, 4) for cls, prob in zip(classes, probabilities)}

        return JSONResponse(status_code=200, content={
            "prediction": prediction,
            "probabilities": proba_dict,
            "computed_features": {
                "bmi": round(input_data.bmi, 2),
                "lifestyle_risk": input_data.lifestyle_risk,
                "age_group": input_data.age_group,
                "city_tier": input_data.city_tier
            }
        })

    except Exception as e:
        return JSONResponse(status_code=500, content={
            "error": str(e)
        })

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8001, reload=True)