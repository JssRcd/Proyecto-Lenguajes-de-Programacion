using Microsoft.EntityFrameworkCore;
using Smart_POS_Back.Models;

namespace Smart_POS_Back.Data;

public class AppDbContext : DbContext
{
    public AppDbContext(DbContextOptions<AppDbContext> options) : base(options)
    {
    }

    // Registramos las tablas
    public DbSet<Usuario> Usuarios { get; set; }
    public DbSet<Producto> Productos { get; set; }
    public DbSet<Venta> Ventas { get; set; }
    public DbSet<DetalleVenta> DetalleVentas { get; set; }

    // Configuración adicional (Opcional, pero recomendada para tus relaciones)
    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        base.OnModelCreating(modelBuilder);
        
        // Aquí podrías configurar reglas extra si fallan las automáticas
    }
}