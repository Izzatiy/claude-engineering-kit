#!/bin/bash
set -e
mkdir -p routes app/Models app/Http/Controllers/Api app/Http/Requests app/Policies database/migrations
cat > composer.json <<'J'
{ "name": "acme/projects", "require": { "php": "^8.3", "laravel/framework": "^12.0" } }
J
cat > routes/api.php <<'P'
<?php
use App\Http\Controllers\Api\ProjectController;
use Illuminate\Support\Facades\Route;
Route::middleware('auth:sanctum')->group(function () {
    Route::get('/projects', [ProjectController::class, 'index']);
    Route::post('/projects', [ProjectController::class, 'store']);
});
P
cat > app/Models/Project.php <<'P'
<?php
namespace App\Models;
use Illuminate\Database\Eloquent\Model;
class Project extends Model {
    protected $fillable = ['name', 'budget', 'owner_id'];
    protected $casts = ['budget' => 'decimal:2'];
    public function owner() { return $this->belongsTo(User::class, 'owner_id'); }
}
P
cat > app/Http/Requests/StoreProjectRequest.php <<'P'
<?php
namespace App\Http\Requests;
use Illuminate\Foundation\Http\FormRequest;
class StoreProjectRequest extends FormRequest {
    public function authorize(): bool { return $this->user() !== null; }
    public function rules(): array { return ['name' => ['required', 'string', 'max:120'], 'budget' => ['required', 'numeric', 'min:0']]; }
}
P
cat > app/Http/Controllers/Api/ProjectController.php <<'P'
<?php
namespace App\Http\Controllers\Api;
use App\Http\Controllers\Controller;
use App\Http\Requests\StoreProjectRequest;
use App\Models\Project;
class ProjectController extends Controller {
    public function index() { return Project::where('owner_id', auth()->id())->paginate(20); }
    public function store(StoreProjectRequest $request) {
        return response()->json($request->user()->projects()->create($request->validated()), 201);
    }
}
P
