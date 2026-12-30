import datetime
import requests
import yfinance as yf

from entity.Fund import Fund
from entity.FundRecord import FundRecord
from facade import FundFacade, FundRecordFacade
from util import AppUtil, CodeConstant

def fetchFund(targetCode):
    response = requests.post(CodeConstant.FUND_NAME_URL, json={ 'data': { 'fundId': targetCode } }, headers=CodeConstant.FUND_RICH_REQUEST_HEADER, verify=False, timeout=CodeConstant.REQUEST_TIMEOUT)
    response = response.json()
    if response['status'] == 0:
        item = response['data']
        entity = Fund()
        # skip if already exist
        code = item['fundId']
        queryEntity = FundFacade.queryByCode(code)
        if queryEntity:
            print('[INFO] fund code<' + code + '> already exists, skipping...')
            return 'CODE_EXIST'
        entity.code = code
        entity.name = item['cName']
        isinResponse = requests.post(CodeConstant.FUND_INFO_URL, json={ 'data': { 'fundId': targetCode } }, headers=CodeConstant.FUND_RICH_REQUEST_HEADER, verify=False, timeout=CodeConstant.REQUEST_TIMEOUT)
        isinResponse = isinResponse.json()
        if isinResponse['status'] == 0:
            for isinItem in isinResponse['data']:
                if isinItem['header'] == 'ISIN Code':
                    isinCode = isinItem['row'][0]
                    # special condition, sometimes it has two different code but same isin code
                    queryEntity = FundFacade.queryByIsinCode(isinCode)
                    if queryEntity:
                        print('[WARN] fund isinCode<' + isinCode + '> already exists, skipping...')
                        return 'ISIN_CODE_EXIST'
                    entity.isin_code = isinCode
                    entity.symbol = yf.Ticker(entity.isin_code).ticker
                if isinItem['header'] == '成立日期':
                    dateStr = isinItem['row'][0]
                    offeringDate = datetime.datetime(int(dateStr[0:4]), int(dateStr[5:7]), int(dateStr[8:10]))
                    entity.offering_date = offeringDate
        entity.currency = item['newPriceCurrency']
        print('[INFO] fetching fund<{code}>\'s symbol...'.format(code = code))
        FundFacade.insert(entity)
        return 'SUCCESS'
    else:
        return 'NO_DATA'

def fetchFundRecords(code: str):
    try:
        fundEntity = FundFacade.queryByCode(code)
        if fundEntity:
            targetDate = fundEntity.offering_date
            records = FundRecordFacade.queryByCode(code)
            if len(records) > 0:
                targetDate = records[-1].date
            requestData = {
                'data': {
                    'fundId': code,
                    'period': 'Customize',
                    'startTime': AppUtil.convertDateToStr(targetDate),
                    'endTime': AppUtil.convertDateToStr(datetime.datetime.now())
                }
            }
            response = requests.post(CodeConstant.FUND_RICH_RECORDS_URL, json = requestData, headers = CodeConstant.FUND_RICH_REQUEST_HEADER, verify=False, timeout=CodeConstant.REQUEST_TIMEOUT)
            richData = response.json()
            response.close()
            for item in richData['data']['tableRow']['priceHistory']:
                date = datetime.datetime(int(item['date'][0:4]), int(item['date'][5:7]), int(item['date'][8:10]))
                price = AppUtil.toPrice(item.get('price'))
                # skip rows without a usable price instead of aborting the whole fetch
                if price is None:
                    print('[WARN] fund<{code}> has invalid price<{price}> on {date}, skipped'.format(code = code, price = item.get('price'), date = item['date']))
                    continue
                entity = FundRecord()
                queryEntity = FundRecordFacade.queryByCodeAndDate(code, date)
                if queryEntity:
                    entity.id = queryEntity.id
                entity.code = code
                entity.date = date
                entity.price = price
                if entity.id:
                    FundRecordFacade.update(entity)
                else:
                    FundRecordFacade.insert(entity)
            return 'SUCCESS'
        else:
            print('[INFO] find no fund with code<{code}>'.format(code = code))
            return 'NO_DATA'
    except Exception as e:
        return str(e)
