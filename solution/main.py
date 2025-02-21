import os
import uvicorn

from typing import Annotated, Any, Sequence
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from pydantic import UUID4
from sqlalchemy import and_, or_, null, select, Select
from sqlalchemy.sql.functions import coalesce
from fastapi import FastAPI, Path, Query, Request
from schemas import (GenderEnum,
                     Advertiser as AdvertiserSchema,
                     ClientUpsert, 
                     Client as ClientSchema,
                     AdvertiserUpsert,
                     MLScore as MLScoreSchema,
                     Campaign as CampaignSchema,
                     CampaignCreate as CampaignCreateSchema,
                     CampaignUpdate as CampaignUpdateSchema,
                     Target as TargetSchema,
                     Ad as AdSchema,
                     AdClick,
                     Stats as StatsSchema,
                     DailyStats as DailyStatsSchema,
                     Time as TimeSchema)
from database import create_db, create_session  # mb refactor
from database import (Client, Advertiser, MLScore,
                      Campaign, Target, Click, Statistic)

from redis import Redis


class DataNotFoundException(Exception):  # Rename
    def __init__(self, name: str):
        self.name = name


class LimitExceedException(Exception):
    def __init__(self, *args):
        super().__init__(*args)


REDIS_HOST = "redis-server"  # os.getenv("REDIS_HOST", "redis-server")
REDIS_PORT = "6379"  # os.getenv("REDIS_PORT", "6379")
r_con = Redis(host=REDIS_HOST, port=REDIS_PORT, db=0, decode_responses=True)


def get_current_day():
    time = r_con.get("time")
    if time is not None:
        return time
    else:
        return 0


NOW = get_current_day()

app = FastAPI(root_path="/api")


@app.exception_handler(RequestValidationError)
async def request_validation_exception_handler(request: Request,
                                               exp: RequestValidationError):
    return JSONResponse(
        status_code=400,
        content={"status": "Wrong request data"}
    )


@app.exception_handler(DataNotFoundException)
async def data_not_found_exception_handler(request: Request,
                                           exp: DataNotFoundException):
    return JSONResponse(
        status_code=404,
        content={"status": f"{exp.name} not found"}
    )


@app.exception_handler(LimitExceedException)
async def limit_exceed_exception_handler(request: Request,
                                         exp: LimitExceedException):
    return JSONResponse(
        status_code=429,
        content={"status": "Click limit exceed"}
    )


@app.get("/ping")
async def ping():
    return "Hello, World!"


# Clients
@app.post("/client/bulk")
async def upsert_clients(new_clients_request: list[ClientUpsert]):
    with create_session() as session:
        try:
            for new_client_request in new_clients_request:
                # Catch wrong data
                client_uuid: UUID4 = UUID4(str(new_client_request.client_id))
                login: str = new_client_request.login
                age: int = new_client_request.age
                location: str = new_client_request.location
                gender: GenderEnum = new_client_request.gender

                new_client: Client = Client(
                    uuid=client_uuid,
                    login=login,
                    age=age,
                    location=location,
                    gender=gender,
                )

                statement: Select = select(Client).where(Client.uuid == client_uuid)
                old_client: Client | None = session.scalars(statement).one_or_none()

                if old_client is None:
                    session.add(new_client)
                else:
                    session.merge(new_client)
            session.commit()
        except Exception as e:
            print(e)
            session.rollback()
            #  raise WrongData
    return JSONResponse(
        content=[client.model_dump() for client in new_clients_request],
        status_code=201
    )


@app.get("/client/{clientId}")
async def get_client_by_id(clientId: UUID4) -> ClientSchema:
    with create_session() as session:
        statement: Select = select(Client).where(
            Client.uuid == clientId
        )  # Catch uuid len error
        client: Client | None = session.scalars(statement).one_or_none()

        if client is None:
            raise DataNotFoundException(name="Client")

        uuid: UUID4 = client.uuid
        login: str = client.login
        age: int = client.age
        location: str = client.location
        gender: GenderEnum = GenderEnum(client.gender)  # Catch wrong gender error

        response: ClientSchema = ClientSchema(
            client_id=uuid, login=login, age=age, location=location, gender=gender
        )
    return response


# Advertisers
@app.post("/advertisers/bulk")
async def upsert_advertisers(new_advertisers_request: list[AdvertiserUpsert]):
    with create_session() as session:
        try:
            # Catch wrong data
            for new_advertiser_request in new_advertisers_request:
                advertiser_uuid: UUID4 = UUID4(
                    str(new_advertiser_request.advertiser_id)
                )
                name: str = new_advertiser_request.name

                new_advertiser: Advertiser = Advertiser(uuid=advertiser_uuid, name=name)

                statement: Select = select(Advertiser).where(
                    Advertiser.uuid == advertiser_uuid
                )
                old_advertiser: Advertiser | None = session.scalars(
                    statement
                ).one_or_none()

                if old_advertiser is None:
                    session.add(new_advertiser)
                else:
                    session.merge(new_advertiser)
            session.commit()
        except Exception as e:
            print(e)
            session.rollback()
            # raise WrongData
    return JSONResponse(
        content=[advertiser.model_dump() for advertiser in new_advertisers_request],
        status_code=201
    )


@app.get("/advertisers/{advertiserId}")
async def get_advertiser_by_id(advertiserId: UUID4):
    with create_session() as session:
        statement: Select = select(Advertiser).where(
            Advertiser.uuid == advertiserId
        )  # Catch uuid len error
        advertiser: Advertiser | None = session.scalars(statement).one_or_none()

        if advertiser is None:
            raise DataNotFoundException(name="Advertiser")

        advertiser_uuid: UUID4 = advertiser.uuid
        name: str = advertiser.name

        response: AdvertiserSchema = AdvertiserSchema(
            advertiser_id=advertiser_uuid, name=name
        )
    return response


# ML score
@app.post("/ml-scores")
async def set_ml_score(request: MLScoreSchema):
    client_id: UUID4 = request.client_id
    advertiser_id: UUID4 = request.advertiser_id
    score: int = request.score
    with create_session() as session:
        try:
            # Check if already exist and adv with client exist
            clt_statement: Select = select(Client).where(Client.uuid == client_id)
            client: Advertiser | None = session.scalars(clt_statement).one_or_none()
             
            adv_statement: Select = select(Advertiser).where(Advertiser.uuid == advertiser_id)
            advertiser: Advertiser | None = session.scalars(adv_statement).one_or_none()

            if client is None or advertiser is None:
                raise DataNotFoundException(name="Advertiser or Client")

            new_score: MLScore = MLScore(
                client_id=client_id, advertiser_id=advertiser_id, score=score
            )
            
            statement: Select = select(MLScore).where(
                and_(
                    MLScore.client_id == client_id,
                    MLScore.advertiser_id == advertiser_id,
                )
            )
            old_score: MLScore | None = session.scalars(statement).one_or_none()

            if old_score is not None:
                session.merge(new_score)
            else:
                session.add(new_score)
            session.commit()
        except Exception as e:
            print(e)
            session.rollback()
    return {"status": "Score added correctly"}


# Campaigns
# !!! CHECK START DATE
@app.post('/advertisers/{advertiserId}/campaigns')
async def add_campaign(advertiserId: UUID4,
                       new_campaign_request: CampaignCreateSchema):
    with create_session() as session:
        try:
            statement: Select = select(Advertiser).where(Advertiser.uuid == advertiserId)
            advertiser: Advertiser | None = session.scalars(statement).one_or_none()

            if advertiser is None:
                raise DataNotFoundException(name="Advertiser")
             
            # Check if already exist and adv exist
            new_campaign: dict[str, Any] = new_campaign_request.model_dump(exclude={"targeting"}) 
            new_target: dict[str, Any] = new_campaign_request.model_dump(include={"targeting"})["targeting"]
            new_campaign["advertiser_id"] = str(advertiserId)

            if new_campaign["start_date"] > new_campaign["end_date"]:
                raise RequestValidationError(errors=[""])
            
            campaign: Campaign = Campaign(**new_campaign)
            
            session.add(campaign)
            session.commit()
            
            new_target["campaign_id"] = campaign.campaign_id
            target: Target = Target(**new_target)
            if target.age_from is not None and target.age_to is not None and target.age_from > target.age_to:
                raise RequestValidationError(errors=[""])
            
            response: dict[str, Any] = {}
            response["campaign_id"] = campaign.campaign_id
            response["advertiser_id"] = str(advertiserId)
            response.update(**new_campaign_request.model_dump())
            response_campaign: CampaignSchema = CampaignSchema(**response)
            
            statistic: Statistic = Statistic(campaign_id=campaign.campaign_id,
                                             date=NOW)
            session.add(statistic)

            session.add(target)
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
    
    return JSONResponse(content=response_campaign.model_dump(exclude_none=True, mode="json"),
                        status_code=201)


@app.get("/advertisers/{advertiserId}/campaigns")
async def get_campaigns(advertiserId: UUID4,
                        size: Annotated[int, Query(gt=0)] = 10,
                        page: Annotated[int, Query(ge=0)] = 1):
    with create_session() as session:
        statement: Select = (
            select(Campaign)
            .where(Campaign.advertiser_id == advertiserId)
            .offset((page - 1) * size)
            .limit(size)
        )
        campaigns: Sequence[Campaign] = session.scalars(statement).all()
        
        if len(campaigns) == 0:
            raise DataNotFoundException("Campaigns")

        campaigns_obj_list: list[CampaignSchema] = []
        for campaign in campaigns:
            campaign_model: CampaignSchema = CampaignSchema.model_validate(campaign,
                                                                           from_attributes=True)
            campaigns_obj_list.append(campaign_model)
        
        return campaigns_obj_list


@app.get("/advertisers/{advertiserId}/campaigns/{campaignId}")
async def get_campaign_by_id(advertiserId: UUID4,
                             campaignId: UUID4):
    with create_session() as session:
        statement: Select = select(Campaign).where(
            and_(
                Campaign.advertiser_id == advertiserId,
                Campaign.campaign_id == campaignId,
            )
        )
        campaign: Campaign | None = session.scalars(statement).one_or_none()
        
        if campaign is None:
            raise DataNotFoundException("Campaign")
        
        campaign_model: CampaignSchema = CampaignSchema.model_validate(campaign,
                                                                       from_attributes=True)

    return campaign_model


@app.put("/advertisers/{advertiserId}/campaigns/{campaignId}")
async def update_campaign(advertiserId: UUID4,
                          campaignId: UUID4,
                          updated_campaign_request: CampaignUpdateSchema):
    with create_session() as session:
        campaign_statement: Select = select(Campaign).where(
            and_(
                Campaign.campaign_id == campaignId,
                Campaign.advertiser_id == advertiserId
            )
        )
        campaign: Campaign | None = session.scalars(campaign_statement).one_or_none()
        
        # target_statement: Select = select(Target).where(Target.campaign_id == campaignId)
        # target: Target | None = session.scalars(target_statement).one_or_none()

        if campaign is None:
            raise DataNotFoundException("Campaign")

        campaign_model: CampaignSchema = CampaignSchema.model_validate(campaign,
                                                                       from_attributes=True)
        dumped_campaign_model: dict[str, Any] = campaign_model.model_dump()
        dumped_campaign_model.update(updated_campaign_request.model_dump(exclude={"targeting"},
                                                                         exclude_none=True))
        
        campaign_model = CampaignSchema.model_validate(dumped_campaign_model)

        del dumped_campaign_model["targeting"]

        dumped_target_model: dict[str, Any] = campaign_model.model_dump(
            include={"targeting"}
        )["targeting"]

        if updated_campaign_request.targeting is not None:
            dumped_target_model.update(updated_campaign_request.targeting
                                       .model_dump(exclude_none=True))
        
        campaign_model.targeting = TargetSchema.model_validate(dumped_target_model)

        dumped_target_model["target_id"] = campaign.targeting.target_id
        dumped_target_model["campaign_id"] = campaign.targeting.campaign_id   
        try:
            updated_target: Target = Target(**dumped_target_model)
            updated_campaign: Campaign = Campaign(**dumped_campaign_model)
            session.merge(updated_campaign)
            session.merge(updated_target)
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
    return campaign_model


@app.delete("/advertisers/{advertiserId}/campaigns/{campaignId}", status_code=204)
async def delete_campaign(advertiserId: UUID4,
                          campaignId: UUID4):
    with create_session() as session:
        campaign_statement: Select = select(Campaign).where(
            and_(
                Campaign.campaign_id == campaignId,
                Campaign.advertiser_id == advertiserId
            )
        )
        campaign: Campaign | None = session.scalars(campaign_statement).one_or_none()
        
        target_statement: Select = select(Target).where(Target.campaign_id == campaignId)
        target: Target | None = session.scalars(target_statement).one_or_none()

        statistic_statement: Select = select(Statistic).where(Statistic.campaign_id == campaignId)
        statistics: list[Statistic] = session.scalars(statistic_statement).all()
        
        click_statement: Select = select(Click).where(Click.ad_id == campaignId)
        clicks: list[Click] = session.scalars(click_statement).all()

        if campaign is None:
            raise DataNotFoundException("Campaign")

        try:
            if statistics:
                for stat in statistics:
                    session.delete(stat)
            if clicks:
                for click in clicks:
                    session.delete(click)
            session.delete(target)
            session.delete(campaign)
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
    return


@app.get("/ads")
async def get_ads(clientId: Annotated[UUID4, Query()]):
    with create_session() as session:
        client_statement: Select = select(Client).where(Client.uuid == clientId)
        client: Client | None = session.scalars(client_statement).one_or_none()

        if client is None:
            raise DataNotFoundException("Client")

        campaign_statement: Select = (
            select(Campaign)
            .join(Target, Campaign.campaign_id == Target.campaign_id)
            .join(
                MLScore,
                or_(
                    and_(
                        MLScore.client_id == str(clientId),
                        MLScore.advertiser_id == Campaign.advertiser_id,
                    )
                ),
            )
            .where(
                and_(
                    or_((gender := Target.gender) == null(), gender == client.gender),
                    or_(
                        (location := Target.location) == null(),
                        location == client.location,
                    ),
                    or_(
                        (age_from := Target.age_from) == null(), age_from <= client.age
                    ),
                    or_((age_to := Target.age_to) == null(), age_to >= client.age),
                    Campaign.start_date <= NOW,
                    Campaign.end_date >= NOW,
                    Campaign.total_impressions < Campaign.impressions_limit
                )
            )
            .order_by(coalesce(MLScore.score, 0).desc())
        )
        campaign: Campaign | None = session.scalars(campaign_statement).first()
        
        if campaign is None:
            raise DataNotFoundException("Campaigns")

        request: AdSchema = AdSchema.model_validate(campaign, from_attributes=True)
        
        stat_statement: Select = (
            select(Statistic).where(
                and_(Statistic.campaign_id == campaign.uuid, Statistic.date == NOW)
            )
            # .order_by(Statistic.date.desc())
        )
        statistic: Statistic | None = session.scalars(stat_statement).first()
        
        is_new: bool = False
        if statistic is None:
            statistic = Statistic(campaign_id=campaign.uuid, date=NOW,
                                  spent_impressions=0, impressions_count=0)
            is_new = True

        statistic.spent_impressions += campaign.cost_per_impression
        statistic.impressions_count += 1
        campaign.total_impressions += 1

        try:
            if is_new:
                session.add(statistic)
            else:
                session.merge(statistic)
            campaign.impressions_count += 1
            session.merge(campaign)
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
    return request


@app.post("/ads/{adId}/click", status_code=204)
async def add_click(adId: Annotated[UUID4, Path()],
                    ad_click_request: AdClick):
    client_id: UUID4 = ad_click_request.client_id
    with create_session() as session:
        try:
            statement: Select = select(Click).where(and_(Click.ad_id == adId,
                                                    Click.client_id == client_id))
            clicked: Click | None = session.scalars(statement).one_or_none()
            
            if clicked is None:
                stat_statement: Select = (
                    select(Statistic)
                    .where(and_(Statistic.campaign_id == adId, Statistic.date == NOW))
                    # .order_by(Statistic.date.desc())
                )
                statistic: Statistic | None = session.scalars(stat_statement).first()
                
                campaign_statement: Select = select(Campaign).where(Campaign.campaign_id == adId)
                campaign: Campaign | None = session.scalars(campaign_statement).one_or_none()

                if campaign is None:
                    raise DataNotFoundException("Ad")
                
                is_new: bool = False
                if statistic is None:
                    statistic = Statistic(campaign_id=adId, date=NOW,
                                          spent_clicks=0, clicks_count=0)
                    is_new = True

                if campaign.clicks_limit >= campaign.total_clicks + 1:
                    statistic.spent_clicks += campaign.cost_per_click
                    statistic.clicks_count += 1
                    campaign.total_clicks += 1
                else:
                    raise LimitExceedException  # Set http code to raise
                
                new_click: Click = Click(ad_id=adId, client_id=client_id)
                
                # statistic_model: StatsSchema = StatsSchema.model_validate(statistic,
                #                                                             from_attributes=True)
                # new_statistic: Statistic = Statistic(**statistic_model.model_dump(exclude={"conversion", "spent_total"}),
                #                                        campaign_id=adId)
                if is_new:
                    session.add(statistic)
                else:
                    session.merge(statistic)
                
                session.merge(campaign)
                session.add(new_click)
                session.commit()
            else:
                return
        except Exception as e:
            session.rollback()
            raise e
    return


# Statistics
@app.get("/stats/campaigns/{campaignId}")
async def get_stat(campaignId: UUID4):
    with create_session() as session:
        statement: Select = (
            select(Statistic)
            .where(Statistic.campaign_id == campaignId)
            .order_by(Statistic.date.desc())
        )
        statistics: list[Statistic] = session.scalars(statement).all()

        if len(statistics) == 0:
            raise DataNotFoundException("Campaign")
        
        response_stat: StatsSchema = StatsSchema()

        for statistic in statistics:
            response_stat.impressions_count += statistic.impressions_count
            response_stat.clicks_count += statistic.clicks_count
            response_stat.spent_impressions += statistic.spent_impressions
            response_stat.spent_clicks += statistic.spent_clicks

    return response_stat
    

@app.get("/stats/advertisers/{advertiserId}/campaigns")
async def get_advertisers_campaigns_stat(advertiserId: UUID4):
    with create_session() as session:
        campaigns_statement: Select = select(Campaign).where(Campaign.advertiser_id == advertiserId)
        campaigns: list[Campaign] = session.scalars(campaigns_statement).all()

        if len(campaigns) == 0:
            raise DataNotFoundException("Campaign")
        
        total_stat: StatsSchema = StatsSchema()

        for campaign in campaigns:
            statistics = campaign.statistics
            for statistic in statistics:
                total_stat.impressions_count += statistic.impressions_count
                total_stat.clicks_count += statistic.clicks_count
                total_stat.spent_impressions += statistic.spent_impressions
                total_stat.spent_clicks += statistic.spent_clicks
    return total_stat


@app.get("/stats/campaigns/{campaignId}/daily")
async def get_daily_stat(campaignId: UUID4):
    with create_session() as session:
        statement: Select = (
            select(Statistic)
            .where(Statistic.campaign_id == campaignId)
            .order_by(Statistic.date)
        )
        statistics: list[Statistic] = session.scalars(statement).all()

        if len(statistics) == 0:
            raise DataNotFoundException("Campaign")
        
        response_stat_list: list[DailyStatsSchema] = [
            DailyStatsSchema.model_validate(stat, from_attributes=True)
            for stat in statistics
        ]
    return response_stat_list


@app.get("/stats/advertisers/{advertiserId}/campaigns/daily")
async def get_advertisers_daily_campaigns_stat(advertiserId: UUID4):
    with create_session() as session:
        campaigns_statement: Select = select(Campaign).where(Campaign.advertiser_id == advertiserId)
        campaigns: list[Campaign] = session.scalars(campaigns_statement).all()

        if len(campaigns) == 0:
            raise DataNotFoundException("Campaign")
        
        stat_by_day: dict[str, DailyStatsSchema] = {}

        for campaign in campaigns:
            statistics: list[Statistic] = campaign.statistics
            for statistic in statistics:
                date = statistic.date
                if date not in stat_by_day:
                    stat_by_day[date] = DailyStatsSchema(date=date)
                daily_stat = stat_by_day[date]
                daily_stat.impressions_count += statistic.impressions_count
                daily_stat.clicks_count += statistic.clicks_count
                daily_stat.spent_impressions += statistic.spent_impressions
                daily_stat.spent_clicks += statistic.spent_clicks
    return sorted(stat_by_day.values(), key=lambda stat: stat.date)


# Time
@app.post("/time/advance")
async def edit_time(time_request: TimeSchema):
    current_date: int = time_request.current_date
    
    global NOW
    NOW = current_date
    r_con.set("time", current_date)

    return time_request


if __name__ == "__main__":
    create_db()
    host: str = os.getenv("SERVER_HOST", "0.0.0.0")
    port: int = 8080
    uvicorn.run(app=app, host=host, port=port)
