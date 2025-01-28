'use strict';

const handleData = function (url, callbackFunctionName = null, callbackErrorFunctionName = null, method = 'GET', body = null, extraParam = null) {
    fetch(url, {
        method: method,
        body: body,
        headers: {
            'content-type': 'application/json'
        }
    })
        .then(function (response) {
            if (!response.ok) {
                console.warn(`>> Probleem bij de fetch(). Statuscode: ${response.status}`);
                if (callbackErrorFunctionName) {
                    console.warn(`>> Callback errorfunctie ${callbackErrorFunctionName.name}(response) wordt opgeroepen`);
                    callbackErrorFunctionName(response);
                }
            } else {
                console.info('>> Er is een response teruggekomen van de server');
                return response.json();
            }
        })
        .then(function (jsonObject) {
            if (jsonObject) {
                console.info('>> JSONobject is aangemaakt');
                if (callbackFunctionName) {
                    console.info(`>> Callbackfunctie ${callbackFunctionName.name ? callbackFunctionName.name : 'anonymous'}(response, extraParam) wordt opgeroepen`);
                    callbackFunctionName(jsonObject, extraParam);
                }
            }
        })
        .catch(function (error) {
            console.warn(`>>fout bij verwerken json: ${error}`);
            if (callbackErrorFunctionName) {
                callbackErrorFunctionName(undefined);
            }
        })
};