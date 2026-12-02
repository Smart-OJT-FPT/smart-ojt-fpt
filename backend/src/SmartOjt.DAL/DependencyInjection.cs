using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using SmartOjt.DAL.Caching;
using SmartOjt.DAL.Data;
using SmartOjt.DAL.Repositories;
using StackExchange.Redis;

namespace SmartOjt.DAL;

/// <summary>
/// Đăng ký tầng Data Access (EF Core 8 SQL Server Database-First, Repositories, Redis).
/// Nguồn: plan/6. Sourcecode Structure/README.md §4 (API -> BLL -> DAL).
/// </summary>
public static class DependencyInjection
{
    public static IServiceCollection AddDataAccess(this IServiceCollection services, IConfiguration configuration)
    {
        var connString = configuration.GetConnectionString("Default")
            ?? "Server=.;Database=SmartOjt;Trusted_Connection=True;TrustServerCertificate=True";

        services.AddDbContext<AppDbContext>(options =>
            options.UseSqlServer(connString));

        var redisConn = configuration["Redis:ConnectionString"];
        if (!string.IsNullOrWhiteSpace(redisConn))
        {
            services.AddSingleton<IConnectionMultiplexer>(_ =>
                ConnectionMultiplexer.Connect(new ConfigurationOptions
                {
                    EndPoints = { redisConn },
                    AbortOnConnectFail = false
                }));
        }

        services.AddScoped(typeof(IRepository<>), typeof(Repository<>));
        services.AddScoped<IUnitOfWork, UnitOfWork>();
        services.AddSingleton<IRedisCacheService, RedisCacheService>();

        return services;
    }
}
