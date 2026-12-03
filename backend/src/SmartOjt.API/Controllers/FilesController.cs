using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SmartOjt.BLL.Integrations;
using SmartOjt.BLL.Interfaces;

namespace SmartOjt.API.Controllers;

/// <summary>Phát CV qua URL ký HMAC có hạn khi dùng LocalFileStorage (BR-AUTH-005).</summary>
[Tags("FILE")]
public sealed class FilesController : BaseApiController
{
    private readonly IFileStorage _storage;

    public FilesController(IFileStorage storage) => _storage = storage;

    [HttpGet("files/cv")]
    [AllowAnonymous]
    [ApiExplorerSettings(IgnoreApi = true)]
    public IActionResult GetCv([FromQuery] string path, [FromQuery] long exp, [FromQuery] string sig)
    {
        var full = (_storage as LocalFileStorage)?.ResolveSigned(path, exp, sig);
        return full is null ? NotFound() : PhysicalFile(full, "application/pdf");
    }
}
