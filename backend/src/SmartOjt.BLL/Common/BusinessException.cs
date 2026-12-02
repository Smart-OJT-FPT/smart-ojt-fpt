namespace SmartOjt.BLL.Common;

public class BusinessException : Exception
{
    public int HttpStatus { get; }
    public string ErrorCode { get; }
    public IReadOnlyList<ErrorDetail> Details { get; }

    public BusinessException(
        int httpStatus,
        string errorCode,
        string message,
        IReadOnlyList<ErrorDetail>? details = null) : base(message)
    {
        HttpStatus = httpStatus;
        ErrorCode = errorCode;
        Details = details ?? Array.Empty<ErrorDetail>();
    }
}
