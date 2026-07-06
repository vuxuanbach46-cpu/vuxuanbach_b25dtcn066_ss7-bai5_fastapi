from datetime import datetime

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

app = FastAPI()

orders_db = [
    {"id": 1, "code": "SP001", "status": "PENDING"},
    {"id": 2, "code": "SP002", "status": "DELIVERED"},
]


def api_response(
    status_code: int,
    message: str,
    data=None,
    error=None,
    path: str = "",
):
    return JSONResponse(
        status_code=status_code,
        content={
            "statusCode": status_code,
            "message": message,
            "data": data,
            "error": error,
            "timestamp": datetime.now().isoformat(),
            "path": path,
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    return api_response(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        message="Failed",
        error="Dữ liệu gửi lên không hợp lệ",
        path=request.url.path,
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(
    request: Request,
    exc: HTTPException,
):
    return api_response(
        status_code=exc.status_code,
        message="Failed",
        error=exc.detail,
        path=request.url.path,
    )


@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc: Exception,
):
    return api_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message="Failed",
        error="Đã xảy ra lỗi hệ thống",
        path=request.url.path,
    )


@app.delete("/orders/{order_id}")
def cancel_order(order_id: int, request: Request):

    order = next(
        (o for o in orders_db if o["id"] == order_id),
        None,
    )

    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy đơn hàng",
        )

    if order["status"] == "DELIVERED":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Không thể hủy đơn hàng đã giao",
        )

    order["status"] = "CANCELLED"

    return api_response(
        status_code=status.HTTP_200_OK,
        message="Hủy đơn hàng thành công",
        data=order,
        path=request.url.path,
    )
